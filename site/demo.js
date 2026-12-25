const get = id => document.getElementById(id);
if (get('pet')) {
  get('pet').onclick = () => {
    get('bubble').textContent = get('bubble').textContent.startsWith('What') ? 'Hi! I’m Miu ♡' : 'What’s on your mind?';
  };
  document.querySelector('form').onsubmit = e => {
    e.preventDefault();
    const input = e.target.querySelector('input');
    if (!input.value.trim()) return;
    const item = document.createElement('li');
    item.textContent = input.value.trim();
    get('notes').append(item);
    item.scrollIntoView({block:'nearest'});
    input.value = '';
  };
  const buttons = [...get('views').children];
  for (const button of buttons) button.onclick = () => {
    for (const tab of buttons) tab.setAttribute('aria-pressed', String(tab === button));
    get('shot').src = button.textContent.toLowerCase()+'.png';
    get('shot').alt = 'Desktop screenshot, '+button.textContent;
  };
  buttons[0].click();
} else if (get('platform')) {
  get('platform').textContent = /Windows/.test(navigator.userAgent) ? 'Windows detected. The x64 portable preview has passed an offscreen launch test.' : 'Only Windows x64 has a tested portable build. Other platforms are unverified.';
}
