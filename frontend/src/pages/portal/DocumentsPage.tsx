
import FileUpload from '@/components/shared/FileUpload';

const DocumentsPage = () => {
  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-2xl font-bold text-gray-900">Upload Documents</h1>
        <p className="text-gray-500">Upload required documents here.</p>
      </div>
      <div className="card p-6">
        <FileUpload />
      </div>
    </div>
  );
};

export default DocumentsPage;
