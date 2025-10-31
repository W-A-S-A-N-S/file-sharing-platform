import { useState } from 'react';
import { filesAPI } from '../api/client';

function FileEdit({ file, onClose, onFileUpdated }) {
  const [filename, setFilename] = useState(file.original_filename);
  const [isPublic, setIsPublic] = useState(file.is_public);
  const [saving, setSaving] = useState(false);
  const [error, setError] = useState('');

  const handleSave = async () => {
    if (!filename.trim()) {
      setError('Filename cannot be empty');
      return;
    }

    setSaving(true);
    setError('');

    try {
      const updateData = {};

      // Only send changed fields
      if (filename !== file.original_filename) {
        updateData.original_filename = filename;
      }
      if (isPublic !== file.is_public) {
        updateData.is_public = isPublic;
      }

      if (Object.keys(updateData).length === 0) {
        // No changes
        onClose();
        return;
      }

      await filesAPI.updateFile(file.id, updateData);

      if (onFileUpdated) {
        onFileUpdated();
      }
      onClose();
    } catch (err) {
      setError(err.response?.data?.detail || 'Failed to update file');
    } finally {
      setSaving(false);
    }
  };

  return (
    <div style={{
      position: 'fixed',
      top: 0,
      left: 0,
      right: 0,
      bottom: 0,
      background: 'rgba(0,0,0,0.5)',
      display: 'flex',
      alignItems: 'center',
      justifyContent: 'center',
      zIndex: 1000
    }}>
      <div style={{
        background: 'white',
        padding: '30px',
        borderRadius: '8px',
        maxWidth: '500px',
        width: '90%'
      }}>
        <h3 style={{ marginTop: 0 }}>Edit File</h3>

        <div style={{ marginBottom: '20px' }}>
          <label style={{ display: 'block', marginBottom: '5px', fontWeight: 'bold' }}>
            Filename
          </label>
          <input
            type="text"
            value={filename}
            onChange={(e) => setFilename(e.target.value)}
            style={{
              width: '100%',
              padding: '8px',
              border: '1px solid #ddd',
              borderRadius: '4px',
              fontSize: '14px'
            }}
          />
        </div>

        <div style={{ marginBottom: '20px' }}>
          <label style={{ display: 'block', marginBottom: '5px', fontWeight: 'bold', color: '#000' }}>
            Public
          </label>
          <label style={{ display: 'flex', alignItems: 'center', cursor: 'pointer' }}>
            <input
              type="checkbox"
              checked={isPublic}
              onChange={(e) => setIsPublic(e.target.checked)}
              style={{ width: '18px', height: '18px' }}
            />
          </label>
        </div>

        {error && (
          <p style={{ color: 'red', marginBottom: '15px' }}>{error}</p>
        )}

        <div style={{ display: 'flex', gap: '10px', justifyContent: 'flex-end' }}>
          <button
            onClick={onClose}
            disabled={saving}
            style={{
              padding: '10px 20px',
              background: '#757575',
              color: 'white',
              border: 'none',
              borderRadius: '4px',
              cursor: saving ? 'not-allowed' : 'pointer'
            }}
          >
            Cancel
          </button>
          <button
            onClick={handleSave}
            disabled={saving}
            style={{
              padding: '10px 20px',
              background: saving ? '#ccc' : '#4CAF50',
              color: 'white',
              border: 'none',
              borderRadius: '4px',
              cursor: saving ? 'not-allowed' : 'pointer'
            }}
          >
            {saving ? 'Saving...' : 'Save'}
          </button>
        </div>
      </div>
    </div>
  );
}

export default FileEdit;
