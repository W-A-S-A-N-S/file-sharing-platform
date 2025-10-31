import { useState, useEffect } from 'react';
import { permissionsAPI } from '../api/client';

function FilePermissions({ file, onClose }) {
  const [permissions, setPermissions] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');
  const [userEmail, setUserEmail] = useState('');
  const [permissionType, setPermissionType] = useState('read');
  const [adding, setAdding] = useState(false);
  const [deletingId, setDeletingId] = useState(null);

  useEffect(() => {
    loadPermissions();
  }, [file.id]);

  const loadPermissions = async () => {
    setLoading(true);
    setError('');
    try {
      const response = await permissionsAPI.getPermissions(file.id);
      setPermissions(response.data);
    } catch (err) {
      setError(err.response?.data?.detail || 'Failed to load permissions');
    } finally {
      setLoading(false);
    }
  };

  const handleAddPermission = async (e) => {
    e.preventDefault();
    if (!userEmail.trim()) {
      setError('Email is required');
      return;
    }

    setAdding(true);
    setError('');

    try {
      await permissionsAPI.addPermission(file.id, {
        user_email: userEmail,
        permission: permissionType
      });
      setUserEmail('');
      setPermissionType('read');
      loadPermissions();
    } catch (err) {
      setError(err.response?.data?.detail || 'Failed to add permission');
    } finally {
      setAdding(false);
    }
  };

  const handleDeletePermission = async (permissionId) => {
    if (!window.confirm('Are you sure you want to remove this permission?')) {
      return;
    }

    setDeletingId(permissionId);
    try {
      await permissionsAPI.deletePermission(file.id, permissionId);
      loadPermissions();
    } catch (err) {
      setError(err.response?.data?.detail || 'Failed to delete permission');
    } finally {
      setDeletingId(null);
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
        maxWidth: '600px',
        width: '90%',
        maxHeight: '80vh',
        overflow: 'auto'
      }}>
        <h3 style={{ marginTop: 0, color: '#000' }}>Manage Permissions</h3>
        <p style={{ marginBottom: '20px', fontSize: '14px', color: '#666' }}>
          File: <strong>{file.original_filename}</strong>
        </p>

        {/* Add Permission Form */}
        <div style={{ marginBottom: '30px', padding: '20px', background: '#f5f5f5', borderRadius: '4px' }}>
          <h4 style={{ marginTop: 0, color: '#000' }}>Add Permission</h4>
          <form onSubmit={handleAddPermission}>
            <div style={{ marginBottom: '15px' }}>
              <label style={{ display: 'block', marginBottom: '5px', fontWeight: 'bold', color: '#000' }}>
                User Email
              </label>
              <input
                type="email"
                value={userEmail}
                onChange={(e) => setUserEmail(e.target.value)}
                placeholder="user@example.com"
                style={{
                  width: '100%',
                  padding: '8px',
                  border: '1px solid #ddd',
                  borderRadius: '4px',
                  fontSize: '14px'
                }}
              />
            </div>

            <div style={{ marginBottom: '15px' }}>
              <label style={{ display: 'block', marginBottom: '5px', fontWeight: 'bold', color: '#000' }}>
                Permission Type
              </label>
              <select
                value={permissionType}
                onChange={(e) => setPermissionType(e.target.value)}
                style={{
                  width: '100%',
                  padding: '8px',
                  border: '1px solid #ddd',
                  borderRadius: '4px',
                  fontSize: '14px'
                }}
              >
                <option value="read">Read (View only)</option>
                <option value="write">Write (View and edit)</option>
              </select>
            </div>

            <button
              type="submit"
              disabled={adding}
              style={{
                padding: '10px 20px',
                background: adding ? '#ccc' : '#4CAF50',
                color: 'white',
                border: 'none',
                borderRadius: '4px',
                cursor: adding ? 'not-allowed' : 'pointer',
                fontSize: '14px'
              }}
            >
              {adding ? 'Adding...' : 'Add Permission'}
            </button>
          </form>
        </div>

        {/* Permissions List */}
        <div>
          <h4 style={{ color: '#000' }}>Current Permissions</h4>
          {loading ? (
            <p style={{ color: '#666' }}>Loading permissions...</p>
          ) : permissions.length === 0 ? (
            <p style={{ color: '#666' }}>No permissions set. This file is only accessible by you.</p>
          ) : (
            <table style={{ width: '100%', borderCollapse: 'collapse', marginTop: '10px' }}>
              <thead>
                <tr style={{ background: '#f0f0f0', borderBottom: '2px solid #ddd' }}>
                  <th style={{ padding: '10px', textAlign: 'left', color: '#000' }}>User ID</th>
                  <th style={{ padding: '10px', textAlign: 'left', color: '#000' }}>Permission</th>
                  <th style={{ padding: '10px', textAlign: 'center', color: '#000' }}>Actions</th>
                </tr>
              </thead>
              <tbody>
                {permissions.map((perm) => (
                  <tr key={perm.id} style={{ borderBottom: '1px solid #eee' }}>
                    <td style={{ padding: '10px', color: '#000' }}>User #{perm.user_id}</td>
                    <td style={{ padding: '10px' }}>
                      <span style={{
                        padding: '3px 8px',
                        borderRadius: '3px',
                        fontSize: '12px',
                        background: perm.permission === 'write' ? '#ffeb3b' : '#e3f2fd',
                        color: '#000'
                      }}>
                        {perm.permission.toUpperCase()}
                      </span>
                    </td>
                    <td style={{ padding: '10px', textAlign: 'center' }}>
                      <button
                        onClick={() => handleDeletePermission(perm.id)}
                        disabled={deletingId === perm.id}
                        style={{
                          padding: '5px 10px',
                          background: deletingId === perm.id ? '#ccc' : '#f44336',
                          color: 'white',
                          border: 'none',
                          borderRadius: '3px',
                          cursor: deletingId === perm.id ? 'not-allowed' : 'pointer',
                          fontSize: '12px'
                        }}
                      >
                        {deletingId === perm.id ? 'Removing...' : 'Remove'}
                      </button>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          )}
        </div>

        {error && (
          <p style={{ color: 'red', marginTop: '15px' }}>{error}</p>
        )}

        <div style={{ marginTop: '20px', textAlign: 'right' }}>
          <button
            onClick={onClose}
            style={{
              padding: '10px 20px',
              background: '#757575',
              color: 'white',
              border: 'none',
              borderRadius: '4px',
              cursor: 'pointer'
            }}
          >
            Close
          </button>
        </div>
      </div>
    </div>
  );
}

export default FilePermissions;
