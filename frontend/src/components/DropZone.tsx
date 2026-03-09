import React from 'react'
import { useDropzone } from 'react-dropzone'
import { UploadCloud } from 'lucide-react'
import { useUpload } from '../hooks/useUpload'

const ACCEPTED = {
  'video/mp4': ['.mp4'],
  'video/x-matroska': ['.mkv'],
  'video/x-msvideo': ['.avi'],
  'video/quicktime': ['.mov'],
}

export function DropZone() {
  const { handleFiles } = useUpload()

  const { getRootProps, getInputProps, isDragActive } = useDropzone({
    onDrop: (accepted) => handleFiles(accepted),
    accept: ACCEPTED,
    multiple: true,
  })

  return (
    <div
      {...getRootProps()}
      className={`flex flex-col items-center justify-center rounded-2xl border-2 border-dashed p-12 cursor-pointer transition-colors
        ${isDragActive ? 'border-blue-500 bg-blue-50' : 'border-gray-300 bg-gray-50 hover:bg-gray-100'}`}
    >
      <input {...getInputProps()} />
      <UploadCloud className="w-14 h-14 text-gray-400 mb-4" />
      {isDragActive ? (
        <p className="text-blue-600 font-semibold text-lg">Drop the videos here…</p>
      ) : (
        <>
          <p className="text-gray-700 font-semibold text-lg">Drag & drop video files here</p>
          <p className="text-gray-400 text-sm mt-1">or click to browse — MP4, MKV, AVI, MOV</p>
        </>
      )}
    </div>
  )
}
