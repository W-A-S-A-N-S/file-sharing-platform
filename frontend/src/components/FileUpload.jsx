import { useState } from 'react';
import { filesAPI } from '../api/client';

function FileUpload({ onFileUploaded }) {
  const [selectedFile, setSelectedFile] = useState(null);
  const [uploading, setUploading] = useState(false);
  const [message, setMessage] = useState('');
  const [uploadedFile, setUploadedFile] = useState(null);

  const handleFileChange = (e) => {
    setSelectedFile(e.target.files[0]);
    setMessage('');
  };

  const handleUpload = async () => {
    if (!selectedFile) {
      setMessage('Please select a file');
      return;
    }

    setUploading(true);
    setMessage('');

    try {
      const response = await filesAPI.uploadFile(selectedFile);
      setUploadedFile(response.data);
      setMessage('File uploaded successfully!');
      setSelectedFile(null);
      // Reset file input
      document.getElementById('file-input').value = '';

      // Notify parent component
      if (onFileUploaded) {
        onFileUploaded();
      }
    } catch (err) {
      setMessage(err.response?.data?.detail || 'Upload failed');
    } finally {
      setUploading(false);
    }
  };

  return (
    <div style={{ maxWidth: '600px', margin: '50px auto', padding: '20px' }}>
      <h2>Upload File</h2>
      <div style={{ marginBottom: '20px' }}>
        <input
          id="file-input"
          type="file"
          onChange={handleFileChange}
          style={{ marginBottom: '10px' }}
        />
        <br />
        <button
          onClick={handleUpload}
          disabled={!selectedFile || uploading}
          style={{ padding: '10px 20px' }}
        >
          {uploading ? 'Uploading...' : 'Upload'}
        </button>
      </div>

      {message && (
        <p style={{ color: message.includes('success') ? 'green' : 'red' }}>
          {message}
        </p>
      )}

      {uploadedFile && (
        <div style={{ marginTop: '20px', padding: '15px', border: '1px solid #ccc' }}>
          <h3>Uploaded File Info:</h3>
          <p><strong>ID:</strong> {uploadedFile.id}</p>
          <p><strong>Filename:</strong> {uploadedFile.original_filename}</p>
          <p><strong>Size:</strong> {(uploadedFile.file_size / 1024 / 1024).toFixed(2)} MB</p>
          <p><strong>Type:</strong> {uploadedFile.file_type}</p>
          <p><strong>Public:</strong> {uploadedFile.is_public ? 'Yes' : 'No'}</p>

          <div style={{ marginTop: '10px' }}>
            <a
              href={filesAPI.downloadFile(uploadedFile.id)}
              target="_blank"
              rel="noopener noreferrer"
              style={{ marginRight: '10px' }}
            >
              Download
            </a>
            {['image', 'video', 'audio'].includes(uploadedFile.file_type) && (
              <a
                href={filesAPI.streamFile(uploadedFile.id)}
                target="_blank"
                rel="noopener noreferrer"
              >
                View/Play
              </a>
            )}
          </div>
        </div>
      )}
    </div>
  );
}

export default FileUpload;
