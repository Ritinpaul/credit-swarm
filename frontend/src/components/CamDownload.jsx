import { FileText, Download } from 'lucide-react'

const API_BASE = import.meta.env.VITE_API_URL || 'http://localhost:8000'

export default function CamDownload({ result }) {
    if (!result || result.status !== 'complete') return null

    const hasDocx = !!result.cam_docx_url
    const hasPdf = !!result.cam_pdf_url

    if (!hasDocx && !hasPdf) return null

    return (
        <div className="glass p-6 rounded-xl">
            <h3 className="text-lg font-semibold mb-4 gradient-text-blue">Credit Appraisal Memo</h3>
            <p className="text-sm text-slate-400 mb-4">
                Download the complete CAM document with all analysis details, scores, and recommendations.
            </p>
            <div className="flex flex-col gap-3">
                {hasDocx && (
                    <a
                        href={`${API_BASE}${result.cam_docx_url}`}
                        download
                        className="flex items-center gap-3 px-4 py-3 rounded-lg bg-orange-500/10 border border-orange-500/20 hover:bg-orange-500/20 transition-colors group"
                    >
                        <FileText className="w-5 h-5 text-orange-400" />
                        <div className="flex-1">
                            <p className="text-sm font-medium text-white">CAM Document (Word)</p>
                            <p className="text-xs text-slate-500">.docx format — editable</p>
                        </div>
                        <Download className="w-4 h-4 text-slate-400 group-hover:text-orange-400 transition-colors" />
                    </a>
                )}
                {hasPdf && (
                    <a
                        href={`${API_BASE}${result.cam_pdf_url}`}
                        download
                        className="flex items-center gap-3 px-4 py-3 rounded-lg bg-red-600/10 border border-red-500/20 hover:bg-red-600/20 transition-colors group"
                    >
                        <FileText className="w-5 h-5 text-red-400" />
                        <div className="flex-1">
                            <p className="text-sm font-medium text-white">CAM Document (PDF)</p>
                            <p className="text-xs text-slate-500">.pdf format — shareable</p>
                        </div>
                        <Download className="w-4 h-4 text-slate-400 group-hover:text-red-400 transition-colors" />
                    </a>
                )}
            </div>
        </div>
    )
}
