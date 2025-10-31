import { useState, useEffect } from 'react';
import { filesAPI } from '../api/client';
import FilePreview from './FilePreview';
import FileEdit from './FileEdit';
import FilePermissions from './FilePermissions';

function FileList({ onFileDeleted }) {
  const [files, setFiles] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');
  const [deletingId, setDeletingId] = useState(null);
  const [previewFile, setPreviewFile] = useState(null);
  const [editingFile, setEditingFile] = useState(null);
  const [permissionsFile, setPermissionsFile] = useState(null);
  const [searchQuery, setSearchQuery] = useState('');
  const [isSearching, setIsSearching] = useState(false);

  useEffect(() => {
    loadFiles();
  }, []);

  const loadFiles = async () => {
    setLoading(true);
    setError('');
    setIsSearching(false);
    setSearchQuery('');
    try {
      const response = await filesAPI.getMyFiles(100, 0);
      setFiles(response.data.files);
    } catch (err) {
      setError(err.response?.data?.detail || 'Failed to load files');
    } finally {
      setLoading(false);
    }
  };

  const handleSearch = async (e) => {
    e.preventDefault();
    if (!searchQuery.trim()) {
      loadFiles();
      return;
    }

    setLoading(true);
    setError('');
    setIsSearching(true);
    try {
      const response = await filesAPI.searchFiles(searchQuery, 100, 0);
      setFiles(response.data.files);
    } catch (err) {
      setError(err.response?.data?.detail || 'Search failed');
    } finally {
      setLoading(false);
    }
  };

  const handleClearSearch = () => {
    setSearchQuery('');
    loadFiles();
  };

  const handleFileUpdated = () => {
    // Reload files after update
    if (isSearching) {
      handleSearch({ preventDefault: () => {} });
    } else {
      loadFiles();
    }
  };

  const handleDownload = async (file) => {
    try {
      const token = localStorage.getItem('access_token');
      const response = await fetch(filesAPI.downloadFile(file.id), {
        headers: {
          'Authorization': `Bearer ${token}`
        }
      });

      if (!response.ok) {
        alert('Failed to download file');
        return;
      }

      const blob = await response.blob();
      const url = URL.createObjectURL(blob);
      const a = document.createElement('a');
      a.href = url;
      a.download = file.original_filename;
      document.body.appendChild(a);
      a.click();
      document.body.removeChild(a);
      URL.revokeObjectURL(url);
    } catch (err) {
      alert('Failed to download file');
      console.error(err);
    }
  };

  const handleDelete = async (fileId) => {
    if (!window.confirm('Are you sure you want to delete this file?')) {
      return;
    }

    setDeletingId(fileId);
    try {
      await filesAPI.deleteFile(fileId);
      // Remove from list
      setFiles(files.filter(f => f.id !== fileId));
      if (onFileDeleted) {
        onFileDeleted();
      }
    } catch (err) {
      alert(err.response?.data?.detail || 'Failed to delete file');
    } finally {
      setDeletingId(null);
    }
  };

  const formatFileSize = (bytes) => {
    if (bytes < 1024) return bytes + ' B';
    if (bytes < 1024 * 1024) return (bytes / 1024).toFixed(2) + ' KB';
    return (bytes / 1024 / 1024).toFixed(2) + ' MB';
  };

  const formatDate = (dateString) => {
    return new Date(dateString).toLocaleString();
  };

  if (loading) {
    return <div style={{ textAlign: 'center', padding: '20px' }}>Loading files...</div>;
  }

  if (error) {
    return (
      <div style={{ textAlign: 'center', padding: '20px', color: 'red' }}>
        <p>{error}</p>
        <button onClick={loadFiles}>Retry</button>
      </div>
    );
  }

  if (files.length === 0) {
    return (
      <div style={{ textAlign: 'center', padding: '40px', color: '#666' }}>
        <p>No files uploaded yet.</p>
        <p>Upload your first file to get started!</p>
      </div>
    );
  }

  return (
    <div style={{ padding: '20px' }}>
      <div style={{ marginBottom: '20px' }}>
        <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '15px' }}>
          <h2>My Files ({files.length})</h2>
          <button onClick={loadFiles} style={{ padding: '5px 15px' }}>
            Refresh
          </button>
        </div>

        <form onSubmit={handleSearch} style={{ display: 'flex', gap: '10px', alignItems: 'center' }}>
          <input
            type="text"
            placeholder="Search files by name..."
            value={searchQuery}
            onChange={(e) => setSearchQuery(e.target.value)}
            style={{
              flex: 1,
              padding: '8px 12px',
              border: '1px solid #ddd',
              borderRadius: '4px',
              fontSize: '14px'
            }}
          />
          <button
            type="submit"
            disabled={loading}
            style={{
              padding: '8px 20px',
              background: '#2196F3',
              color: 'white',
              border: 'none',
              borderRadius: '4px',
              cursor: loading ? 'not-allowed' : 'pointer',
              fontSize: '14px'
            }}
          >
            Search
          </button>
          {isSearching && (
            <button
              type="button"
              onClick={handleClearSearch}
              style={{
                padding: '8px 20px',
                background: '#757575',
                color: 'white',
                border: 'none',
                borderRadius: '4px',
                cursor: 'pointer',
                fontSize: '14px'
              }}
            >
              Clear
            </button>
          )}
        </form>

        {isSearching && (
          <p style={{ marginTop: '10px', fontSize: '14px', color: '#666' }}>
            Showing search results for: <strong>"{searchQuery}"</strong>
          </p>
        )}
      </div>

      <div style={{ overflowX: 'auto' }}>
        <table style={{ width: '100%', borderCollapse: 'collapse' }}>
          <thead>
            <tr style={{ background: '#f0f0f0', borderBottom: '2px solid #ddd' }}>
              <th style={{ padding: '10px', textAlign: 'left' }}>Name</th>
              <th style={{ padding: '10px', textAlign: 'left' }}>Type</th>
              <th style={{ padding: '10px', textAlign: 'left' }}>Size</th>
              <th style={{ padding: '10px', textAlign: 'left' }}>Uploaded</th>
              <th style={{ padding: '10px', textAlign: 'left' }}>Public</th>
              <th style={{ padding: '10px', textAlign: 'center' }}>Actions</th>
            </tr>
          </thead>
          <tbody>
            {files.map((file) => (
              <tr key={file.id} style={{ borderBottom: '1px solid #eee' }}>
                <td style={{ padding: '10px' }}>
                  <strong>{file.original_filename}</strong>
                </td>
                <td style={{ padding: '10px' }}>
                  <span style={{
                    padding: '3px 8px',
                    borderRadius: '3px',
                    fontSize: '12px',
                    background: '#e3f2fd',
                    color: '#1976d2'
                  }}>
                    {file.file_type}
                  </span>
                </td>
                <td style={{ padding: '10px' }}>{formatFileSize(file.file_size)}</td>
                <td style={{ padding: '10px', fontSize: '14px', color: '#666' }}>
                  {formatDate(file.created_at)}
                </td>
                <td style={{ padding: '10px' }}>
                  {file.is_public ? (
                    <span style={{ color: 'green' }}>Yes</span>
                  ) : (
                    <span style={{ color: '#999' }}>No</span>
                  )}
                </td>
                <td style={{ padding: '10px', textAlign: 'center' }}>
                  <div style={{ display: 'flex', gap: '5px', justifyContent: 'center', flexWrap: 'wrap' }}>
                    <button
                      onClick={() => handleDownload(file)}
                      style={{
                        padding: '5px 10px',
                        background: '#4CAF50',
                        color: 'white',
                        border: 'none',
                        borderRadius: '3px',
                        cursor: 'pointer',
                        fontSize: '12px'
                      }}
                    >
                      Download
                    </button>
                    {['image', 'video', 'audio'].includes(file.file_type) && (
                      <button
                        onClick={() => setPreviewFile(file)}
                        style={{
                          padding: '5px 10px',
                          background: '#2196F3',
                          color: 'white',
                          border: 'none',
                          borderRadius: '3px',
                          cursor: 'pointer',
                          fontSize: '12px'
                        }}
                      >
                        View
                      </button>
                    )}
                    <button
                      onClick={() => setEditingFile(file)}
                      style={{
                        padding: '5px 10px',
                        background: '#FF9800',
                        color: 'white',
                        border: 'none',
                        borderRadius: '3px',
                        cursor: 'pointer',
                        fontSize: '12px'
                      }}
                    >
                      Edit
                    </button>
                    <button
                      onClick={() => setPermissionsFile(file)}
                      style={{
                        padding: '5px 10px',
                        background: '#9C27B0',
                        color: 'white',
                        border: 'none',
                        borderRadius: '3px',
                        cursor: 'pointer',
                        fontSize: '12px'
                      }}
                    >
                      Share
                    </button>
                    <button
                      onClick={() => handleDelete(file.id)}
                      disabled={deletingId === file.id}
                      style={{
                        padding: '5px 10px',
                        background: deletingId === file.id ? '#ccc' : '#f44336',
                        color: 'white',
                        border: 'none',
                        borderRadius: '3px',
                        cursor: deletingId === file.id ? 'not-allowed' : 'pointer',
                        fontSize: '12px'
                      }}
                    >
                      {deletingId === file.id ? 'Deleting...' : 'Delete'}
                    </button>
                  </div>
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>

      {previewFile && (
        <FilePreview
          file={previewFile}
          onClose={() => setPreviewFile(null)}
        />
      )}

      {editingFile && (
        <FileEdit
          file={editingFile}
          onClose={() => setEditingFile(null)}
          onFileUpdated={handleFileUpdated}
        />
      )}

      {permissionsFile && (
        <FilePermissions
          file={permissionsFile}
          onClose={() => setPermissionsFile(null)}
        />
      )}
    </div>
  );
}

export default FileList;
