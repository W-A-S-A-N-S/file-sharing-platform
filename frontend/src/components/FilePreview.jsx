import { useState, useEffect } from 'react';
import { filesAPI } from '../api/client';

function FilePreview({ file, onClose }) {
  const [mediaUrl, setMediaUrl] = useState('');

  useEffect(() => {
    // Fetch file with authorization
    const fetchFile = async () => {
      try {
        console.log('Loading file:', file.original_filename, 'Type:', file.file_type, 'MIME:', file.mime_type);
        const token = localStorage.getItem('access_token');
        const response = await fetch(filesAPI.streamFile(file.id), {
          headers: {
            'Authorization': `Bearer ${token}`
          }
        });

        if (!response.ok) {
          console.error('Failed to fetch file:', response.status, response.statusText);
          return;
        }

        // Get blob with correct MIME type
        const blob = await response.blob();
        console.log('Blob loaded, size:', blob.size, 'type:', blob.type);

        // Create blob with explicit MIME type for better compatibility
        const typedBlob = new Blob([blob], { type: file.mime_type || 'image/gif' });
        const url = URL.createObjectURL(typedBlob);
        console.log('Object URL created:', url);
        setMediaUrl(url);
      } catch (err) {
        console.error('Failed to load media:', err);
      }
    };

    fetchFile();

    return () => {
      if (mediaUrl) {
        URL.revokeObjectURL(mediaUrl);
      }
    };
  }, [file.id, file.mime_type]);

  return (
    <div style={{
      position: 'fixed',
      top: 0,
      left: 0,
      right: 0,
      bottom: 0,
      background: 'rgba(0,0,0,0.8)',
      display: 'flex',
      alignItems: 'center',
      justifyContent: 'center',
      zIndex: 1000
    }}>
      <div style={{
        background: 'white',
        padding: '20px',
        borderRadius: '8px',
        maxWidth: '90%',
        maxHeight: '90%',
        overflow: 'auto',
        position: 'relative'
      }}>
        <button
          onClick={onClose}
          style={{
            position: 'absolute',
            top: '10px',
            right: '10px',
            padding: '10px 15px',
            background: '#f44336',
            color: 'white',
            border: 'none',
            borderRadius: '4px',
            cursor: 'pointer',
            zIndex: 10
          }}
        >
          Close
        </button>

        <h3 style={{ marginTop: 0 }}>{file.original_filename}</h3>

        {file.file_type === 'image' && mediaUrl && (
          <img
            src={mediaUrl}
            alt={file.original_filename}
            style={{ maxWidth: '100%', maxHeight: '70vh' }}
          />
        )}

        {file.file_type === 'video' && mediaUrl && (
          <video
            controls
            autoPlay
            style={{ maxWidth: '100%', maxHeight: '70vh' }}
          >
            <source src={mediaUrl} type={file.mime_type} />
            Your browser does not support the video tag.
          </video>
        )}

        {file.file_type === 'audio' && mediaUrl && (
          <audio controls autoPlay style={{ width: '100%' }}>
            <source src={mediaUrl} type={file.mime_type} />
            Your browser does not support the audio tag.
          </audio>
        )}

        {!mediaUrl && (
          <div style={{ padding: '40px', textAlign: 'center' }}>
            Loading...
          </div>
        )}
      </div>
    </div>
  );
}

export default FilePreview;
