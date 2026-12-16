// Keep each source link usable even when the browser cannot display PDFs inline.
document.addEventListener('DOMContentLoaded', () => {
  const questions = document.querySelectorAll('li > a[href*="#page="]');
  if (!questions.length || !navigator.pdfViewerEnabled) return;
  const dialog = document.createElement('dialog');
  dialog.setAttribute('aria-labelledby', 'reader-heading');
  dialog.innerHTML = '<div class="reader-bar"><strong id="reader-heading"></strong><a target="_blank" rel="noopener">Open original PDF</a><button type="button" autofocus>Close</button></div><iframe title="Official GATE question paper"></iframe>';
  const style = document.createElement('style');
  style.textContent = 'dialog{box-sizing:border-box;width:min(960px,96vw);max-width:96vw;border:1px solid #9db3a8;padding:0;border-radius:8px;color:#173b34}dialog::backdrop{background:#132a24ba}.reader-bar{display:flex;flex-wrap:wrap;align-items:center;gap:12px;padding:12px}.reader-bar strong{flex:1}.reader-bar button{font:inherit;border:1px solid #99aa9d;padding:4px 10px;border-radius:4px;background:#fff;cursor:pointer}dialog iframe{display:block;width:100%;height:72vh;border:0}';
  document.head.append(style);
  document.body.append(dialog);
  const frame = dialog.querySelector('iframe');
  dialog.querySelector('button').onclick = () => dialog.close();
  dialog.addEventListener('close', () => frame.removeAttribute('src'));
  for (const link of questions) {
    link.addEventListener('click', event => {
      if (event.ctrlKey || event.metaKey || event.altKey || event.shiftKey || typeof dialog.showModal !== 'function') return;
      event.preventDefault();
      dialog.querySelector('strong').textContent = link.textContent;
      dialog.querySelector('a').href = link.href;
      frame.src = link.href;
      dialog.showModal();
    });
  }
});
