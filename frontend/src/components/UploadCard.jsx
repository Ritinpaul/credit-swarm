import { useState, useCallback } from 'react'
import { useDropzone } from 'react-dropzone'
import { useNavigate } from 'react-router-dom'
import { uploadDocuments, startAnalysis } from '../lib/api'
import { FileText, Upload, X, Loader2, Building2 } from 'lucide-react'

const SECTORS = [
    '', 'Manufacturing', 'IT / Software', 'Pharmaceuticals', 'FMCG',
    'Infrastructure', 'Real Estate', 'Textiles', 'Agriculture',
    'Auto & Ancillary', 'Chemicals', 'Steel & Metals', 'Retail', 'Other',
]

export default function UploadCard() {
    const navigate = useNavigate()
    const [companyName, setCompanyName] = useState('')
    const [sector, setSector] = useState('')
    const [files, setFiles] = useState([])
    const [loading, setLoading] = useState(false)
    const [error, setError] = useState('')

    const onDrop = useCallback((accepted) => {
        setFiles((prev) => [...prev, ...accepted])
        setError('')
    }, [])

    const { getRootProps, getInputProps, isDragActive } = useDropzone({
        onDrop,
        accept: {
            'application/pdf': ['.pdf'],
            'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet': ['.xlsx'],
            'application/vnd.ms-excel': ['.xls'],
        },
        maxSize: 50 * 1024 * 1024, // 50 MB
    })

    const removeFile = (index) => {
        setFiles((prev) => prev.filter((_, i) => i !== index))
    }

    const handleSubmit = async () => {
        if (!companyName.trim()) {
            setError('Company name is required')
            return
        }
        if (files.length === 0) {
            setError('Upload at least one document')
            return
        }

        setLoading(true)
        setError('')

        try {
            const uploadResp = await uploadDocuments(companyName, files, sector)
            await startAnalysis(uploadResp.analysis_id)
            navigate(`/analysis/${uploadResp.analysis_id}`)
        } catch (err) {
            setError(err.message || 'Upload failed. Please try again.')
            setLoading(false)
        }
    }

    const totalSize = files.reduce((sum, f) => sum + f.size, 0)

    return (
        <div className="glass rounded-2xl p-8 max-w-2xl mx-auto">
            {/* Header */}
            <div className="flex items-center gap-3 mb-6">
                <div className="w-10 h-10 rounded-xl bg-orange-500/20 flex items-center justify-center">
                    <Upload className="w-5 h-5 text-orange-400" />
                </div>
                <div>
                    <h3 className="text-xl font-semibold text-white">New Credit Analysis</h3>
                    <p className="text-sm text-slate-400">Upload company financials for AI-powered credit assessment</p>
                </div>
            </div>

            {/* Company Name */}
            <div className="mb-4">
                <label className="block text-sm font-medium text-slate-300 mb-1.5">
                    <Building2 className="w-4 h-4 inline mr-1.5" />
                    Company Name *
                </label>
                <input
                    type="text"
                    value={companyName}
                    onChange={(e) => setCompanyName(e.target.value)}
                    placeholder="e.g. Tata Steel Ltd"
                    className="w-full px-4 py-2.5 rounded-lg bg-[#1A1A1A] border border-white/[0.06] text-slate-200 placeholder-slate-500 focus:outline-none focus:border-orange-500/50 focus:ring-1 focus:ring-orange-500/20 transition-all"
                />
            </div>

            {/* Sector */}
            <div className="mb-6">
                <label className="block text-sm font-medium text-slate-300 mb-1.5">Sector (optional)</label>
                <select
                    value={sector}
                    onChange={(e) => setSector(e.target.value)}
                    className="w-full px-4 py-2.5 rounded-lg bg-[#1A1A1A] border border-white/[0.06] text-slate-200 focus:outline-none focus:border-orange-500/50 focus:ring-1 focus:ring-orange-500/20 transition-all"
                >
                    {SECTORS.map((s) => (
                        <option key={s} value={s}>{s || 'Select sector...'}</option>
                    ))}
                </select>
            </div>

            {/* Dropzone */}
            <div
                {...getRootProps()}
                className={`border-2 border-dashed rounded-xl p-8 text-center cursor-pointer transition-all duration-200 ${isDragActive
                    ? 'border-orange-500 bg-orange-500/5'
                    : 'border-white/[0.08] hover:border-orange-500/40 hover:bg-orange-900/10'
                    }`}
            >
                <input {...getInputProps()} />
                <div className="flex flex-col items-center gap-2">
                    <Upload className={`w-8 h-8 ${isDragActive ? 'text-orange-400' : 'text-slate-500'}`} />
                    <p className="text-slate-300 font-medium">
                        {isDragActive ? 'Drop files here...' : 'Drag & drop documents here'}
                    </p>
                    <p className="text-sm text-slate-500">
                        or click to browse · PDF, Excel · Max 50 MB each
                    </p>
                </div>
            </div>

            {/* File List */}
            {files.length > 0 && (
                <div className="mt-4 space-y-2">
                    {files.map((file, i) => (
                        <div
                            key={`${file.name}-${i}`}
                            className="flex items-center justify-between px-4 py-2.5 rounded-lg bg-[#1A1A1A] border border-white/[0.06]"
                        >
                            <div className="flex items-center gap-3 min-w-0">
                                <FileText className="w-4 h-4 text-orange-400 flex-shrink-0" />
                                <span className="text-sm text-slate-300 truncate">{file.name}</span>
                                <span className="text-xs text-slate-500 flex-shrink-0">
                                    {(file.size / 1024 / 1024).toFixed(1)} MB
                                </span>
                            </div>
                            <button onClick={() => removeFile(i)} className="p-1 hover:bg-white/[0.05] rounded">
                                <X className="w-4 h-4 text-slate-400" />
                            </button>
                        </div>
                    ))}
                    <p className="text-xs text-slate-500 text-right">
                        {files.length} file{files.length > 1 ? 's' : ''} · {(totalSize / 1024 / 1024).toFixed(1)} MB total
                    </p>
                </div>
            )}

            {/* Error */}
            {error && (
                <div className="mt-4 px-4 py-2.5 rounded-lg bg-red-500/10 border border-red-500/20 text-red-400 text-sm">
                    {error}
                </div>
            )}

            {/* Submit */}
            <button
                onClick={handleSubmit}
                disabled={loading}
                className="mt-6 w-full py-3 rounded-xl font-semibold text-white bg-gradient-to-r from-orange-500 to-red-500 hover:from-orange-400 hover:to-red-400 disabled:opacity-50 disabled:cursor-not-allowed transition-all flex items-center justify-center gap-2 shadow-glow-sm hover:shadow-glow"
            >
                {loading ? (
                    <>
                        <Loader2 className="w-5 h-5 animate-spin" />
                        Launching Analysis...
                    </>
                ) : (
                    <>
                        <Upload className="w-5 h-5" />
                        Start 18-Agent Analysis
                    </>
                )}
            </button>
        </div>
    )
}
