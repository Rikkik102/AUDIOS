import { useState, useEffect } from 'react'
import { UploadCloud, FileVideo, Play, Download, Loader2, AlertCircle } from 'lucide-react'
import './index.css'

function App() {
  const [selectedFile, setSelectedFile] = useState(null)
  const [selectedPreset, setSelectedPreset] = useState('')
  const [isProcessing, setIsProcessing] = useState(false)
  const [error, setError] = useState('')
  const [outputVideoUrl, setOutputVideoUrl] = useState(null)
  const [presetVideos, setPresetVideos] = useState([])

  useEffect(() => {
    const fetchPresets = async () => {
      try {
        const apiUrl = import.meta.env.VITE_API_URL || 'http://localhost:5000'
        const response = await fetch(`${apiUrl}/presets`)
        if (response.ok) {
          const data = await response.json()
          setPresetVideos(data.presets || [])
        }
      } catch (err) {
        console.error("Failed to load preset videos", err)
      }
    }
    fetchPresets()
  }, [])

  const handleFileChange = (e) => {
    if (e.target.files && e.target.files[0]) {
      setSelectedFile(e.target.files[0])
      setSelectedPreset('') // clear preset if file uploaded
      setError('')
      setOutputVideoUrl(null)
    }
  }

  const handlePresetSelect = (preset) => {
    setSelectedPreset(preset)
    setSelectedFile(null) // clear file if preset selected
    setError('')
    setOutputVideoUrl(null)
  }

  const handleProcess = async () => {
    if (!selectedFile && !selectedPreset) {
      setError('Please upload a video or select a preset.')
      return
    }

    setIsProcessing(true)
    setError('')
    setOutputVideoUrl(null)

    const formData = new FormData()
    if (selectedFile) {
      formData.append('video', selectedFile)
    } else if (selectedPreset) {
      formData.append('preset', selectedPreset)
    }

    try {
      // Use API URL from env or fallback to localhost for dev
      const apiUrl = import.meta.env.VITE_API_URL || 'http://localhost:5000'
      const response = await fetch(`${apiUrl}/process`, {
        method: 'POST',
        body: formData,
      })

      if (!response.ok) {
        const errData = await response.json().catch(() => ({}))
        throw new Error(errData.error || errData.details || 'Processing failed. Please try again.')
      }

      // Convert the response to a blob url for the video player
      const blob = await response.blob()
      const url = URL.createObjectURL(blob)
      setOutputVideoUrl(url)
    } catch (err) {
      setError(err.message)
    } finally {
      setIsProcessing(false)
    }
  }

  return (
    <div className="app-container">
      <header className="app-header">
        <h1>AUDIOS</h1>
        <p>AI-Powered Sound Design Generator</p>
      </header>

      <main className="main-content">
        <section className="input-section card">
          <h2>Input Video</h2>
          <div className="input-split">
            <div className="upload-box">
              <input 
                type="file" 
                id="file-upload" 
                accept="video/*" 
                onChange={handleFileChange}
                className="hidden-input"
              />
              <label htmlFor="file-upload" className={`upload-label ${selectedFile ? 'active' : ''}`}>
                <UploadCloud size={48} />
                <span>{selectedFile ? selectedFile.name : 'Click to upload your video'}</span>
              </label>
            </div>

            <div className="preset-section">
              <h3>Or Choose a Sample</h3>
              <div className="preset-grid">
                {presetVideos.length === 0 && <p style={{color: 'var(--text-muted)'}}>No presets found.</p>}
                {presetVideos.map((preset) => (
                  <button
                    key={preset}
                    className={`preset-btn ${selectedPreset === preset ? 'selected' : ''}`}
                    onClick={() => handlePresetSelect(preset)}
                  >
                    <FileVideo size={20} />
                    <span>{preset}</span>
                  </button>
                ))}
              </div>
            </div>
          </div>

          <button 
            className="process-btn" 
            onClick={handleProcess} 
            disabled={isProcessing || (!selectedFile && !selectedPreset)}
          >
            {isProcessing ? (
              <>
                <Loader2 className="spin" size={20} />
                Processing...
              </>
            ) : (
              <>
                <Play size={20} />
                Generate Audio
              </>
            )}
          </button>
        </section>

        {error && (
          <div className="error-box">
            <AlertCircle size={24} />
            <p>{error}</p>
          </div>
        )}

        {outputVideoUrl && (
          <section className="output-section card">
            <h2>Result</h2>
            <div className="video-player">
              <video controls src={outputVideoUrl} className="result-video" />
            </div>
            <a href={outputVideoUrl} download="audios_output.mp4" className="download-btn">
              <Download size={20} />
              Download Video
            </a>
          </section>
        )}
      </main>
    </div>
  )
}

export default App
