package org.miu.pocket;
import android.app.*;
import android.os.*;
import android.content.*;
import android.database.*;
import android.database.sqlite.*;
import android.media.*;
import android.widget.*;
import android.view.*;
import android.net.Uri;
import java.io.*;
import java.util.*;

public class Main extends Activity {
    SQLiteDatabase db;
    LinearLayout root;
    EditText text, search;
    Spinner stage;
    ListView list;
    MediaRecorder mic;
    MediaPlayer player;
    File audio;
    Uri stream;
    Button record;
    String[] states={"Note","Saved","Interested","Preparing","Applied","Interview","Offer","Rejected","Archived"};
    ArrayList<Integer> ids=new ArrayList<>();
    void toast(String msg){Toast.makeText(this,msg,Toast.LENGTH_LONG).show();}
    Button action(String name,View.OnClickListener cb){
        Button b=new Button(this);b.setText(name);b.setOnClickListener(cb);root.addView(b);return b;
    }
    public void onCreate(Bundle saved){
        super.onCreate(saved);
        db=openOrCreateDatabase("pocket",MODE_PRIVATE,null);
        db.execSQL("CREATE TABLE IF NOT EXISTS items(id INTEGER PRIMARY KEY AUTOINCREMENT, body TEXT, status TEXT, path TEXT, mime TEXT)");
        root=new LinearLayout(this);root.setOrientation(LinearLayout.VERTICAL);root.setPadding(32,90,32,80);root.setBackgroundColor(0xfffff4f6);
        text=new EditText(this);text.setHint("Miu   •   What's on your mind?");root.addView(text);
        Intent intent=getIntent();
        if(Intent.ACTION_SEND.equals(intent.getAction())){
            text.setText(intent.getCharSequenceExtra(Intent.EXTRA_TEXT));
            stream=intent.getParcelableExtra(Intent.EXTRA_STREAM);
            if(stream!=null && !"content".equals(stream.getScheme()))stream=null;
            if(stream!=null)text.setHint("Shared attachment • add a caption");
        }
        stage=new Spinner(this);stage.setAdapter(new ArrayAdapter<>(this,android.R.layout.simple_spinner_dropdown_item,states));root.addView(stage);
        action("Save",v->save());
        record=action("Record voice note",v->voice());
        search=new EditText(this);search.setHint("Search or filter by stage");root.addView(search);
        action("Search",v->refresh());
        list=new ListView(this);root.addView(list,new LinearLayout.LayoutParams(-1,0,1));
        list.setOnItemClickListener((a,v,p,id)->options(ids.get(p)));
        setContentView(root);refresh();
    }
    void add(String body,String path,String mime){
        db.execSQL("INSERT INTO items(body,status,path,mime) VALUES(?,?,?,?)",new Object[]{body,stage.getSelectedItem().toString(),path,mime});
        text.setText("");refresh();
    }
    void save(){
        String body=text.getText().toString();
        if(stream==null){if(!body.trim().isEmpty())add(body,"","");return;}
        File out=new File(getFilesDir(),UUID.randomUUID().toString());
        try(InputStream in=getContentResolver().openInputStream(stream);OutputStream f=new FileOutputStream(out)){
            if(in==null)throw new IOException();
            byte[] buf=new byte[32768];int n,total=0;
            while((n=in.read(buf))>0){if((total+=n)>100000000)throw new IOException();f.write(buf,0,n);}
            add(body+" [attachment]",out.getName(),getIntent().getType());stream=null;
        }catch(Exception e){out.delete();toast("Cannot import file • limit 100 MB");}
    }
    void refresh(){
        ids.clear();ArrayList<String> labels=new ArrayList<>();
        try(Cursor c=db.rawQuery("select id,status,body from items where body||status like ? order by id desc",new String[]{"%"+search.getText()+"%"})){
            while(c.moveToNext()){ids.add(c.getInt(0));labels.add(c.getString(1)+"   •   "+c.getString(2));}
        }
        list.setAdapter(new ArrayAdapter<>(this,android.R.layout.simple_list_item_1,labels));
    }
    void options(int id){
        try(Cursor c=db.rawQuery("select body,path,mime from items where id=?",new String[]{""+id})){
            if(!c.moveToFirst())return;
            String body=c.getString(0),path=c.getString(1),mime=c.getString(2);
            ArrayList<String> choices=new ArrayList<>(Arrays.asList("Change stage","Remind in one hour","Delete"));
            if(!path.isEmpty())choices.add("Export attachment");
            if("audio/mp4".equals(mime))choices.add("Play");
            new AlertDialog.Builder(this).setTitle(body).setItems(choices.toArray(new String[0]),(d,k)->{
                if(k==0)new AlertDialog.Builder(this).setItems(states,(x,i)->{db.execSQL("update items set status=? where id=?",new Object[]{states[i],id});refresh();}).show();
                if(k==1){
                    if(Build.VERSION.SDK_INT>=33 && checkSelfPermission("android.permission.POST_NOTIFICATIONS")!=0){
                        requestPermissions(new String[]{"android.permission.POST_NOTIFICATIONS"},5);toast("Grant permission and retry");return;
                    }
                    getSystemService(AlarmManager.class).set(AlarmManager.RTC_WAKEUP,System.currentTimeMillis()+3600000,alarm(body,id));toast("Reminder scheduled");
                }
                if(k==2){getSystemService(AlarmManager.class).cancel(alarm(body,id));db.delete("items","id=?",new String[]{""+id});if(!path.isEmpty())new File(getFilesDir(),path).delete();refresh();}
                if(k==3){exportPath=path;startActivityForResult(new Intent(Intent.ACTION_CREATE_DOCUMENT).setType(mime==null?"application/octet-stream":mime).putExtra(Intent.EXTRA_TITLE,path),7);}
                if(k==4)try{if(player!=null)player.release();player=new MediaPlayer();player.setDataSource(new File(getFilesDir(),path).getPath());player.prepare();player.start();}catch(Exception e){toast("Playback unavailable");}
            }).show();
        }
    }
    String exportPath;
    protected void onActivityResult(int code,int result,Intent data){
        super.onActivityResult(code,result,data);
        if(code==7 && result==RESULT_OK && exportPath!=null){
            try(InputStream in=openFileInput(exportPath);OutputStream out=getContentResolver().openOutputStream(data.getData())){
                byte[] b=new byte[8192];int n;while((n=in.read(b))>0)out.write(b,0,n);
            }catch(Exception e){toast("Export failed");}
        }
    }
    PendingIntent alarm(String body,int id){
        return PendingIntent.getBroadcast(this,id,new Intent(this,Reminder.class).putExtra("body",body).putExtra("id",id),PendingIntent.FLAG_UPDATE_CURRENT|PendingIntent.FLAG_IMMUTABLE);
    }
    void voice(){
        if(mic!=null){finishVoice();return;}
        if(checkSelfPermission("android.permission.RECORD_AUDIO")!=0){requestPermissions(new String[]{"android.permission.RECORD_AUDIO"},2);toast("Tap Record again after granting access");return;}
        audio=new File(getFilesDir(),UUID.randomUUID()+".m4a");
        try{
            mic=new MediaRecorder();mic.setAudioSource(MediaRecorder.AudioSource.MIC);mic.setOutputFormat(MediaRecorder.OutputFormat.MPEG_4);
            mic.setAudioEncoder(MediaRecorder.AudioEncoder.AAC);mic.setOutputFile(audio.getPath());mic.prepare();mic.start();record.setText("Recording • stop and save");
        }catch(Exception e){if(mic!=null)mic.release();mic=null;audio.delete();toast("Cannot record");}
    }
    void finishVoice(){
        try{mic.stop();add("Voice note "+text.getText(),audio.getName(),"audio/mp4");}
        catch(RuntimeException e){audio.delete();toast("Recording too short");}
        finally{mic.release();mic=null;record.setText("Record voice note");}
    }
    protected void onPause(){if(mic!=null)finishVoice();if(player!=null){player.release();player=null;}super.onPause();}
    protected void onDestroy(){db.close();super.onDestroy();}
}
