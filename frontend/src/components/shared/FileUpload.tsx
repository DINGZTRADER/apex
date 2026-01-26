import { useState } from 'react';
import { UploadCloud, File, X } from 'lucide-react';

const FileUpload = () => {
    const [file, setFile] = useState<File | null>(null);
    const [isDragging, setIsDragging] = useState(false);

    const handleFileChange = (e: React.ChangeEvent<HTMLInputElement>) => {
        if (e.target.files && e.target.files.length > 0) {
            setFile(e.target.files[0]);
        }
    };

    const handleUpload = () => {
        if (file) {
            console.log('Uploading:', file.name);
            // Here you would typically use an API client to upload the file
            // For example:
            // const formData = new FormData();
            // formData.append('file', file);
            // api.documents.upload(formData);
        }
    };

    const handleDragEnter = (e: React.DragEvent<HTMLDivElement>) => {
        e.preventDefault();
        e.stopPropagation();
        setIsDragging(true);
    };

    const handleDragLeave = (e: React.DragEvent<HTMLDivElement>) => {
        e.preventDefault();
        e.stopPropagation();
        setIsDragging(false);
    };

    const handleDragOver = (e: React.DragEvent<HTMLDivElement>) => {
        e.preventDefault();
        e.stopPropagation();
    };

    const handleDrop = (e: React.DragEvent<HTMLDivElement>) => {
        e.preventDefault();
        e.stopPropagation();
        setIsDragging(false);
        if (e.dataTransfer.files && e.dataTransfer.files.length > 0) {
            setFile(e.dataTransfer.files[0]);
            e.dataTransfer.clearData();
        }
    };
    
    const formatBytes = (bytes: number, decimals = 2) => {
        if (bytes === 0) return '0 Bytes';
        const k = 1024;
        const dm = decimals < 0 ? 0 : decimals;
        const sizes = ['Bytes', 'KB', 'MB', 'GB', 'TB'];
        const i = Math.floor(Math.log(bytes) / Math.log(k));
        return parseFloat((bytes / Math.pow(k, i)).toFixed(dm)) + ' ' + sizes[i];
    }

    return (
        <div className="w-full">
            <div
                onDragEnter={handleDragEnter}
                onDragLeave={handleDragLeave}
                onDragOver={handleDragOver}
                onDrop={handleDrop}
                className={`border-2 border-dashed rounded-lg p-8 text-center transition-colors
                    ${isDragging ? 'border-primary bg-primary-50' : 'border-gray-300'}`}
            >
                <input
                    type="file"
                    id="file-upload"
                    className="hidden"
                    onChange={handleFileChange}
                />
                <label htmlFor="file-upload" className="cursor-pointer">
                    <div className="flex flex-col items-center">
                        <UploadCloud className="w-12 h-12 text-gray-400" />
                        <p className="mt-2 text-sm text-gray-600">
                            <span className="font-medium text-primary">Click to upload</span> or drag and drop
                        </p>
                        <p className="text-xs text-gray-500">PDF, DOCX, or PNG (MAX. 10MB)</p>
                    </div>
                </label>
            </div>

            {file && (
                <div className="mt-4 p-4 border rounded-lg flex items-center justify-between bg-gray-50">
                    <div className="flex items-center gap-3">
                        <File className="w-6 h-6 text-gray-500" />
                        <div>
                            <p className="text-sm font-medium text-gray-800">{file.name}</p>
                            <p className="text-xs text-gray-500">{formatBytes(file.size)}</p>
                        </div>
                    </div>
                    <button
                        onClick={() => setFile(null)}
                        className="p-1 rounded-full hover:bg-gray-200"
                    >
                        <X className="w-4 h-4 text-gray-500" />
                    </button>
                </div>
            )}

            <button
                onClick={handleUpload}
                disabled={!file}
                className="w-full mt-4 px-4 py-2 bg-primary text-white font-medium rounded-lg 
                           hover:bg-primary-600 disabled:bg-gray-300 disabled:cursor-not-allowed 
                           transition-colors"
            >
                Upload Document
            </button>
        </div>
    );
};

export default FileUpload;
