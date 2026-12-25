package org.miu.pocket;
import android.app.*;
import android.content.*;

public class Reminder extends BroadcastReceiver {
    public void onReceive(Context c, Intent i) {
        NotificationManager nm=c.getSystemService(NotificationManager.class);
        nm.createNotificationChannel(new NotificationChannel("tasks","Miu reminders",3));
        Notification n=new Notification.Builder(c,"tasks").setSmallIcon(android.R.drawable.ic_popup_reminder)
            .setContentTitle("Miu").setContentText(i.getStringExtra("body"))
            .setVisibility(Notification.VISIBILITY_PRIVATE).build();
        try { nm.notify(i.getIntExtra("id",1),n); } catch(SecurityException ignored) {}
    }
}
