import React, { useState, useEffect } from 'react';
import { useNavigate } from 'react-router-dom';
import {
  UploadCloud,
  FileSpreadsheet,
  ArrowRight,
  ArrowLeft,
  Building2,
  CheckCircle2,
  AlertCircle,
  Sparkles,
} from 'lucide-react';
import { importsApi, plantsApi } from '../services/api';
import { ImportPreviewResponse, ImportUploadResponse, Plant } from '../types';

const CANONICAL_TARGETS = [
  { key: 'asset_id', label: 'Asset Tag / ID', required: true },
  { key: 'model', label: 'Model Name / Number', required: true },
  { key: 'manufacturer', label: 'Manufacturer / OEM', required: false },
  { key: 'part_number', label: 'Part Number (P/N)', required: false },
  { key: 'serial_number', label: 'Serial Number (S/N)', required: false },
  { key: 'plant', label: 'Plant Site', required: false },
  { key: 'category', label: 'Equipment Category', required: false },
  { key: 'quantity', label: 'Quantity', required: false },
  { key: 'location', label: 'Area / Cabinet Location', required: false },
  { key: 'installation_date', label: 'Installation Date', required: false },
];

export const ImportPage: React.FC = () => {
  const navigate = useNavigate();
  const [step, setStep] = useState<1 | 2 | 3>(1);
  const [file, setFile] = useState<File | null>(null);
  const [plants, setPlants] = useState<Plant[]>([]);
  const [defaultPlantId, setDefaultPlantId] = useState<string>('');

  const [uploadResult, setUploadResult] = useState<ImportUploadResponse | null>(null);
  const [mapping, setMapping] = useState<Record<string, string>>({});
  const [previewResult, setPreviewResult] = useState<ImportPreviewResponse | null>(null);

  const [loading, setLoading] = useState<boolean>(false);
  const [committing, setCommitting] = useState<boolean>(false);

  useEffect(() => {
    plantsApi.list().then((res) => {
      setPlants(res);
      if (res.length > 0) setDefaultPlantId(res[0].id);
    });
  }, []);

  const handleFileUpload = async () => {
    if (!file) return;
    setLoading(true);
    try {
      const res = await importsApi.upload(file, defaultPlantId || undefined);
      setUploadResult(res);
      setMapping(res.suggested_mapping || {});
      setStep(2);
    } catch (err) {
      console.error(err);
      alert('Failed to upload and parse file. Please verify format (.xlsx, .xls, .csv).');
    } finally {
      setLoading(false);
    }
  };

  const handlePreview = async () => {
    if (!uploadResult) return;
    setLoading(true);
    try {
      const res = await importsApi.preview(uploadResult.import_id, mapping);
      setPreviewResult(res);
      setStep(3);
    } catch (err) {
      console.error(err);
      alert('Failed to validate mapping preview.');
    } finally {
      setLoading(false);
    }
  };

  const handleCommit = async () => {
    if (!uploadResult) return;
    setCommitting(true);
    try {
      await importsApi.commit(uploadResult.import_id, mapping);
      navigate('/equipment');
    } catch (err) {
      console.error(err);
      alert('Failed to commit import.');
    } finally {
      setCommitting(false);
    }
  };

  return (
    <div className="space-y-6 max-w-5xl mx-auto pb-12">
      {/* 1. Header */}
      <div>
        <h1 className="text-3xl font-extrabold tracking-tight text-[#202023]">
          Import Equipment Data
        </h1>
        <p className="text-sm text-zinc-500 font-medium mt-0.5">
          Bulk ingest industrial equipment inventories via Excel (.xlsx) or CSV with automated Scout field mapping
        </p>
      </div>

      {/* Stepper Progress Bar */}
      <div className="bg-white p-4 rounded-[24px] border border-[#E2E4EA]/60 shadow-[0_4px_20px_-4px_rgba(0,0,0,0.03)]">
        <div className="flex items-center justify-between max-w-2xl mx-auto">
          <div className="flex items-center gap-2">
            <div
              className={`w-7 h-7 rounded-full flex items-center justify-center text-xs font-black ${
                step >= 1 ? 'bg-[#202023] text-[#D8FF3E]' : 'bg-zinc-100 text-zinc-400'
              }`}
            >
              1
            </div>
            <span className={`text-xs font-bold ${step >= 1 ? 'text-[#202023]' : 'text-zinc-400'}`}>
              File Upload
            </span>
          </div>

          <div className={`h-0.5 flex-1 mx-4 ${step >= 2 ? 'bg-[#202023]' : 'bg-zinc-200'}`} />

          <div className="flex items-center gap-2">
            <div
              className={`w-7 h-7 rounded-full flex items-center justify-center text-xs font-black ${
                step >= 2 ? 'bg-[#202023] text-[#D8FF3E]' : 'bg-zinc-100 text-zinc-400'
              }`}
            >
              2
            </div>
            <span className={`text-xs font-bold ${step >= 2 ? 'text-[#202023]' : 'text-zinc-400'}`}>
              Column Mapping
            </span>
          </div>

          <div className={`h-0.5 flex-1 mx-4 ${step >= 3 ? 'bg-[#202023]' : 'bg-zinc-200'}`} />

          <div className="flex items-center gap-2">
            <div
              className={`w-7 h-7 rounded-full flex items-center justify-center text-xs font-black ${
                step === 3 ? 'bg-[#202023] text-[#D8FF3E]' : 'bg-zinc-100 text-zinc-400'
              }`}
            >
              3
            </div>
            <span className={`text-xs font-bold ${step === 3 ? 'text-[#202023]' : 'text-zinc-400'}`}>
              Validation & Ingest
            </span>
          </div>
        </div>
      </div>

      {/* Step 1: Upload Dropzone */}
      {step === 1 && (
        <div className="bg-white p-8 rounded-[24px] border border-[#E2E4EA]/60 shadow-[0_4px_20px_-4px_rgba(0,0,0,0.03)] space-y-6">
          <div>
            <label className="block text-xs font-bold text-zinc-700 mb-1.5">
              Default Plant Destination
            </label>
            <select
              value={defaultPlantId}
              onChange={(e) => setDefaultPlantId(e.target.value)}
              className="w-full max-w-md px-4 py-2.5 text-xs bg-[#f8f9fb] border border-[#E2E4EA] rounded-xl focus:outline-none focus:ring-2 focus:ring-[#202023] font-semibold"
            >
              {plants.map((p) => (
                <option key={p.id} value={p.id}>
                  {p.name} ({p.code})
                </option>
              ))}
            </select>
          </div>

          {/* Drop Area */}
          <div
            onClick={() => document.getElementById('file-upload-input')?.click()}
            className="border-2 border-dashed border-zinc-300 hover:border-[#202023] hover:bg-[#B8AEF5]/5 transition-all rounded-[24px] p-12 text-center cursor-pointer space-y-3"
          >
            <input
              id="file-upload-input"
              type="file"
              accept=".xlsx,.xls,.csv"
              className="hidden"
              onChange={(e) => {
                if (e.target.files && e.target.files[0]) {
                  setFile(e.target.files[0]);
                }
              }}
            />
            <div className="w-16 h-16 rounded-2xl bg-zinc-100 text-[#202023] flex items-center justify-center mx-auto shadow-xs">
              <UploadCloud className="w-8 h-8" />
            </div>
            <div>
              <div className="text-sm font-extrabold text-[#202023]">
                {file ? file.name : 'Click to select or drag and drop spreadsheet file'}
              </div>
              <p className="text-xs text-zinc-400 mt-1 font-medium">Supports .xlsx, .xls, and .csv formats</p>
            </div>
          </div>

          <div className="flex justify-end pt-2">
            <button
              disabled={!file || loading}
              onClick={handleFileUpload}
              className="inline-flex items-center gap-2 px-6 py-2.5 rounded-full bg-[#202023] hover:bg-black text-white text-xs font-bold shadow-sm disabled:opacity-50 cursor-pointer hover:scale-[1.02]"
            >
              {loading ? 'Parsing Headers...' : 'Continue to Column Mapping'}
              <ArrowRight className="w-4 h-4 text-[#D8FF3E]" />
            </button>
          </div>
        </div>
      )}

      {/* Step 2: Column Mapping */}
      {step === 2 && uploadResult && (
        <div className="bg-white p-8 rounded-[24px] border border-[#E2E4EA]/60 shadow-[0_4px_20px_-4px_rgba(0,0,0,0.03)] space-y-6">
          <div className="flex items-center justify-between pb-4 border-b border-zinc-100">
            <div>
              <h2 className="text-base font-extrabold text-[#202023]">Map Spreadsheet Columns</h2>
              <p className="text-xs text-zinc-500 font-medium">Scout Agent has automatically detected matching target attributes</p>
            </div>
            <span className="px-3.5 py-1 rounded-full bg-[#D8FF3E]/30 text-[#202023] text-xs font-black">
              {uploadResult.total_rows} Records Detected
            </span>
          </div>

          <div className="space-y-3">
            {CANONICAL_TARGETS.map((target) => (
              <div key={target.key} className="flex items-center justify-between p-3.5 rounded-[18px] bg-[#f8f9fb] border border-[#E2E4EA]/60">
                <div className="w-1/2">
                  <div className="text-xs font-bold text-[#202023]">
                    {target.label} {target.required && <span className="text-red-500 font-black">*</span>}
                  </div>
                  <div className="text-[10px] text-zinc-400 font-mono">{target.key}</div>
                </div>

                <div className="w-1/2">
                  <select
                    value={mapping[target.key] || ''}
                    onChange={(e) => setMapping({ ...mapping, [target.key]: e.target.value })}
                    className="w-full px-3.5 py-2 text-xs bg-white border border-[#E2E4EA] rounded-xl focus:outline-none focus:ring-2 focus:ring-[#202023] font-medium"
                  >
                    <option value="">-- Do Not Import --</option>
                    {uploadResult.headers.map((h) => (
                      <option key={h} value={h}>
                        {h}
                      </option>
                    ))}
                  </select>
                </div>
              </div>
            ))}
          </div>

          <div className="flex items-center justify-between pt-4 border-t border-zinc-100">
            <button
              onClick={() => setStep(1)}
              className="px-5 py-2.5 rounded-full text-xs font-bold text-zinc-600 hover:bg-zinc-100 cursor-pointer"
            >
              ← Back
            </button>
            <button
              disabled={loading}
              onClick={handlePreview}
              className="inline-flex items-center gap-2 px-6 py-2.5 rounded-full bg-[#202023] hover:bg-black text-white text-xs font-bold shadow-sm cursor-pointer hover:scale-[1.02]"
            >
              {loading ? 'Validating...' : 'Preview Validation'}
              <ArrowRight className="w-4 h-4 text-[#D8FF3E]" />
            </button>
          </div>
        </div>
      )}

      {/* Step 3: Validation & Commit */}
      {step === 3 && previewResult && (
        <div className="bg-white p-8 rounded-[24px] border border-[#E2E4EA]/60 shadow-[0_4px_20px_-4px_rgba(0,0,0,0.03)] space-y-6">
          <div className="flex items-center justify-between pb-4 border-b border-zinc-100">
            <div>
              <h2 className="text-base font-extrabold text-[#202023]">Validation & Ingestion Summary</h2>
              <p className="text-xs text-zinc-500 font-medium">Review validated rows before writing to PostgreSQL database</p>
            </div>
            <div className="flex items-center gap-2">
              <span className="px-3.5 py-1 rounded-full bg-[#D8FF3E]/30 text-[#202023] text-xs font-black">
                {previewResult.valid_rows} Valid
              </span>
              {previewResult.invalid_rows > 0 && (
                <span className="px-3.5 py-1 rounded-full bg-red-100 text-red-700 text-xs font-black">
                  {previewResult.invalid_rows} Invalid
                </span>
              )}
            </div>
          </div>

          {/* Sample Preview Table */}
          <div className="overflow-x-auto border border-[#E2E4EA] rounded-[18px]">
            <table className="w-full text-left text-xs">
              <thead className="bg-[#f8f9fb] text-[#202023] font-extrabold border-b border-[#E2E4EA]">
                <tr>
                  <th className="py-3 px-4">Asset ID</th>
                  <th className="py-3 px-4">Model</th>
                  <th className="py-3 px-4">Manufacturer</th>
                  <th className="py-3 px-4">Part #</th>
                  <th className="py-3 px-4">Status</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-zinc-100 font-medium">
                {previewResult.sample_valid.slice(0, 5).map((row, idx) => (
                  <tr key={idx} className="hover:bg-zinc-50">
                    <td className="py-3 px-4 font-mono font-bold text-[#202023]">{row.asset_id}</td>
                    <td className="py-3 px-4 font-extrabold text-[#202023]">{row.model}</td>
                    <td className="py-3 px-4 text-zinc-600">{row.manufacturer || 'OEM'}</td>
                    <td className="py-3 px-4 font-mono text-zinc-400">{row.part_number || '-'}</td>
                    <td className="py-3 px-4 text-emerald-600 font-black">✓ Ready</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>

          <div className="flex items-center justify-between pt-4 border-t border-zinc-100">
            <button
              onClick={() => setStep(2)}
              className="px-5 py-2.5 rounded-full text-xs font-bold text-zinc-600 hover:bg-zinc-100 cursor-pointer"
            >
              ← Back to Mapping
            </button>
            <button
              disabled={committing || previewResult.valid_rows === 0}
              onClick={handleCommit}
              className="inline-flex items-center gap-2 px-6 py-2.5 rounded-full bg-[#202023] hover:bg-black text-white text-xs font-bold shadow-sm disabled:opacity-50 cursor-pointer hover:scale-[1.02]"
            >
              {committing ? 'Writing to Database...' : `Commit ${previewResult.valid_rows} Equipment Records`}
              <CheckCircle2 className="w-4 h-4 text-[#D8FF3E]" />
            </button>
          </div>
        </div>
      )}
    </div>
  );
};
