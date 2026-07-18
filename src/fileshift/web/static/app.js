const dropzone = document.getElementById('dropzone');
const fileInput = document.getElementById('fileInput');
const convertBtn = document.getElementById('convertBtn');
const formatSelect = document.getElementById('formatSelect');
const status = document.getElementById('status');

let currentFile = null;

dropzone.addEventListener('click', () => fileInput.click());
fileInput.addEventListener('change', e => { currentFile = e.target.files[0]; dropzone.innerText = currentFile.name; });
dropzone.addEventListener('dragover', e => { e.preventDefault(); dropzone.classList.add('dragover'); });
dropzone.addEventListener('dragleave', e => { e.preventDefault(); dropzone.classList.remove('dragover'); });
dropzone.addEventListener('drop', e => { e.preventDefault(); dropzone.classList.remove('dragover'); currentFile = e.dataTransfer.files[0]; dropzone.innerText = currentFile.name; });

convertBtn.addEventListener('click', async () => {
    if (!currentFile) { status.innerText = 'Select a file first!'; return; }
    const formData = new FormData();
    formData.append('file', currentFile);
    formData.append('to_format', formatSelect.value);
    
    status.innerText = 'Converting...';
    try {
        const response = await fetch('/convert', { method: 'POST', body: formData });
        if (!response.ok) throw new Error('Conversion failed');
        const blob = await response.blob();
        const url = window.URL.createObjectURL(blob);
        const a = document.createElement('a');
        a.href = url;
        const nameParts = currentFile.name.split('.');
        nameParts.pop();
        a.download = `${nameParts.join('.')}.${formatSelect.value}`;
        a.click();
        status.innerText = 'Success!';
    } catch (e) {
        status.innerText = e.message;
    }
});
