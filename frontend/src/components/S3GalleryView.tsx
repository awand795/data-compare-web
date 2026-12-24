import React, { useEffect, useMemo, useRef, useState } from 'react';
import {
  Images,
  Plus,
  Pencil,
  Trash2,
  Folder,
  FolderOpen,
  ChevronRight,
  RefreshCw,
  Upload,
  CheckSquare,
  Square,
  Calendar,
  Search,
  X,
  ChevronLeft,
  ChevronDown,
  ExternalLink,
  PlugZap,
  Eye,
  EyeOff,
  Loader2,
  Database,
  AlertTriangle,
  PanelLeftClose,
  PanelLeftOpen,
  HardDrive,
  ArrowUpLeft,
  Download,
  KeyRound,
  Copy,
  Check,
  Code2,
  RotateCw,
  ImagePlus,
  FileText,
  FileSpreadsheet,
  FolderUp,
  Play,
  Pause,
  Server,
  Clock,
} from 'lucide-react';
import clsx from 'clsx';
import { useAppStore } from '../store/useAppStore';

interface S3Profile {
  id: string;
  name: string;
  accessKey: string;
  secretKey: string;
  region: string;
  endpointUrl?: string | null;
  hasSecret?: boolean;
  createdAt?: string;
  updatedAt?: string;
}

interface S3ApiToken {
  id: string;
  name: string;
  token: string;
  profileId: string;
  bucket: string;
  basePrefix?: string | null;
  allowGet: boolean;
  allowUpload: boolean;
  allowDelete: boolean;
  active: boolean;
  createdAt?: string;
  updatedAt?: string;
}

interface S3BucketInfo {
  name: string;
  creationDate?: string | null;
  isManual?: boolean;
}

interface S3FolderInfo {
  name: string;
  prefix: string;
  hasSubfolders?: boolean;
}

interface S3GalleryItem {
  key: string;
  fileName: string;
  contentType?: string;
  fileType?: string;
  size: number;
  lastModified: string;
  dateKey: string;
  url: string;
}

interface S3SyncJob {
  id: string;
  name: string;
  profileId: string;
  bucket: string;
  basePrefix: string;
  sshHost: string;
  sshPort: number;
  sshUsername: string;
  sshPassword: string;
  sshKeyFile: string;
  hasPassword: boolean;
  hasKeyFile: boolean;
  sourcePath: string;
  allowedExtensions: string;
  concurrency: number;
  overwrite: boolean;
  cronExpression: string;
  isActive: boolean;
  status: string;
  totalFiles: number;
  uploadedCount: number;
  skippedCount: number;
  failedCount: number;
  lastMessage: string;
  lastRunAt?: string | null;
}

interface S3SyncLogItem {
  relPath: string;
  fileSize: number;
  s3Key: string;
  status: string;
  errorMessage: string;
  updatedAt?: string | null;
}

type S3FileKind = 'image' | 'pdf' | 'excel' | 'word';

function getFileKind(fileNameOrKey: string, explicitType?: string): S3FileKind {
  if (explicitType === 'pdf' || explicitType === 'excel' || explicitType === 'word' || explicitType === 'image') {
    return explicitType;
  }
  const ext = fileNameOrKey.split('.').pop()?.toLowerCase() || '';
  if (ext === 'pdf') return 'pdf';
  if (ext === 'xls' || ext === 'xlsx' || ext === 'csv') return 'excel';
  if (ext === 'doc' || ext === 'docx') return 'word';
  return 'image';
}

const SUPPORTED_EXTS = new Set([
  'jpg', 'jpeg', 'png', 'gif', 'webp', 'bmp', 'svg', 'avif', 'heic', 'jfif',
  'pdf', 'xls', 'xlsx', 'csv', 'doc', 'docx',
]);

function isSupportedUploadFile(file: File): boolean {
  const ext = file.name.split('.').pop()?.toLowerCase() || '';
  return SUPPORTED_EXTS.has(ext) || file.type.startsWith('image/') || file.type === 'application/pdf';
}

const S3_UPLOAD_ACCEPT =
  'image/*,.pdf,.xls,.xlsx,.csv,.doc,.docx,application/pdf,application/vnd.ms-excel,application/vnd.openxmlformats-officedocument.spreadsheetml.sheet,application/msword,application/vnd.openxmlformats-officedocument.wordprocessingml.document';

interface S3ObjectsResponse {
  bucket: string;
  prefix: string;
  month: string;
  region: string;
  folders: S3FolderInfo[];
  items: S3GalleryItem[];
  totalCount?: number;
  dateCounts?: Record<string, number>;
  isTruncated: boolean;
  nextContinuationToken?: string | null;
}

const COMMON_REGIONS = [
  { value: 'ap-southeast-1', label: 'ap-southeast-1 (Singapore)' },
  { value: 'ap-southeast-3', label: 'ap-southeast-3 (Jakarta)' },
  { value: 'us-east-1', label: 'us-east-1 (N. Virginia)' },
  { value: 'us-west-2', label: 'us-west-2 (Oregon)' },
  { value: 'ap-northeast-1', label: 'ap-northeast-1 (Tokyo)' },
  { value: 'eu-west-1', label: 'eu-west-1 (Ireland)' },
  { value: 'eu-central-1', label: 'eu-central-1 (Frankfurt)' },
];

const MONTH_SHORT_ID = ['Jan', 'Feb', 'Mar', 'Apr', 'Mei', 'Jun', 'Jul', 'Agu', 'Sep', 'Okt', 'Nov', 'Des'];
const MONTH_FULL_ID = [
  'Januari',
  'Februari',
  'Maret',
  'April',
  'Mei',
  'Juni',
  'Juli',
  'Agustus',
  'September',
  'Oktober',
  'November',
  'Desember',
];

const formatMonthLabel = (yyyyMm: string): string => {
  if (!yyyyMm) return 'Semua Bulan';
  const [yStr, mStr] = yyyyMm.split('-');
  const m = Number(mStr);
  if (!yStr || isNaN(m) || m < 1 || m > 12) return yyyyMm;
  return `${MONTH_FULL_ID[m - 1]} ${yStr}`;
};

const getCurrentMonthYYYYMM = (): string => {
  const now = new Date();
  const y = now.getFullYear();
  const m = String(now.getMonth() + 1).padStart(2, '0');
  return `${y}-${m}`;
};

const getTodayYYYYMMDD = (): string => {
  const now = new Date();
  const y = now.getFullYear();
  const m = String(now.getMonth() + 1).padStart(2, '0');
  const d = String(now.getDate()).padStart(2, '0');
  return `${y}-${m}-${d}`;
};

const formatShortDateLabel = (yyyyMmDd: string): string => {
  if (!yyyyMmDd) return 'Semua Tanggal';
  const parts = yyyyMmDd.split('-').map(Number);
  if (parts.length !== 3 || parts.some(isNaN)) return yyyyMmDd;
  return `${String(parts[2]).padStart(2, '0')} ${MONTH_SHORT_ID[parts[1] - 1]} ${parts[0]}`;
};

const formatBytes = (bytes: number): string => {
  if (!bytes || bytes <= 0) return '0 B';
  const units = ['B', 'KB', 'MB', 'GB'];
  const idx = Math.min(Math.floor(Math.log(bytes) / Math.log(1024)), units.length - 1);
  const val = bytes / Math.pow(1024, idx);
  return `${val >= 10 || idx === 0 ? val.toFixed(0) : val.toFixed(1)} ${units[idx]}`;
};

const formatDateHeading = (dateKey: string): string => {
  if (!dateKey || dateKey === 'unknown') return 'Tanggal Tidak Diketahui';
  const parts = dateKey.split('-').map(Number);
  if (parts.length !== 3 || parts.some(isNaN)) return dateKey;
  const d = new Date(parts[0], parts[1] - 1, parts[2]);
  return d.toLocaleDateString('id-ID', {
    weekday: 'long',
    day: 'numeric',
    month: 'long',
    year: 'numeric',
  });
};

const formatDateTime = (iso: string): string => {
  if (!iso) return '-';
  const d = new Date(iso);
  if (isNaN(d.getTime())) return iso;
  return d.toLocaleString('id-ID', {
    day: '2-digit',
    month: 'short',
    year: 'numeric',
    hour: '2-digit',
    minute: '2-digit',
  });
};

const parseCsvRow = (line: string): string[] => {
  const result: string[] = [];
  let current = '';
  let inQuotes = false;
  for (let i = 0; i < line.length; i++) {
    const ch = line[i];
    if (ch === '"') {
      if (inQuotes && line[i + 1] === '"') {
        current += '"';
        i++;
      } else {
        inQuotes = !inQuotes;
      }
    } else if (ch === ',' && !inQuotes) {
      result.push(current.trim());
      current = '';
    } else {
      current += ch;
    }
  }
  result.push(current.trim());
  return result;
};

const parseAwsAccessKeysCsv = (text: string): { accessKey?: string; secretKey?: string } | null => {
  const cleaned = text.replace(/^\uFEFF/, '').trim();
  const lines = cleaned.split(/\r?\n/).map((l) => l.trim()).filter(Boolean);
  if (lines.length === 0) return null;

  if (lines.length >= 2) {
    const headers = parseCsvRow(lines[0]).map((h) => h.toLowerCase().replace(/\s+/g, ''));
    const values = parseCsvRow(lines[1]);

    const accessIdx = headers.findIndex((h) => h.includes('accesskey'));
    const secretIdx = headers.findIndex((h) => h.includes('secret'));

    if (accessIdx !== -1 && secretIdx !== -1 && values[accessIdx] && values[secretIdx]) {
      return { accessKey: values[accessIdx], secretKey: values[secretIdx] };
    }
    if (values.length >= 2 && values[0].startsWith('AKIA')) {
      return { accessKey: values[0], secretKey: values[1] };
    }
  }

  const firstRow = parseCsvRow(lines[0]);
  if (firstRow.length >= 2 && firstRow[0].startsWith('AKIA')) {
    return { accessKey: firstRow[0], secretKey: firstRow[1] };
  }
  return null;
};

const getSavedBucketsForProfile = (profileId: string): string[] => {
  if (!profileId) return [];
  try {
    const raw = localStorage.getItem(`s3_saved_buckets_${profileId}`);
    if (raw) {
      const parsed = JSON.parse(raw);
      if (Array.isArray(parsed)) return parsed.filter((x) => typeof x === 'string' && x.trim());
    }
    const legacy = localStorage.getItem(`s3_manual_bucket_${profileId}`);
    if (legacy && legacy.trim()) return [legacy.trim()];
  } catch {
    // ignore
  }
  return [];
};

const saveBucketsForProfile = (profileId: string, list: string[]) => {
  if (!profileId) return;
  try {
    localStorage.setItem(`s3_saved_buckets_${profileId}`, JSON.stringify(list));
  } catch {
    // ignore
  }
};

export const S3GalleryView: React.FC = () => {
  const addToast = useAppStore((s) => s.addToast);

  // Sidebar layout
  const [sidebarOpen, setSidebarOpen] = useState(true);

  // Profiles
  const [profiles, setProfiles] = useState<S3Profile[]>([]);
  const [selectedProfileId, setSelectedProfileId] = useState<string>('');
  const [loadingProfiles, setLoadingProfiles] = useState(false);

  // Profile Modal
  const [isProfileModalOpen, setIsProfileModalOpen] = useState(false);
  const [editingProfileId, setEditingProfileId] = useState<string | null>(null);
  const [formName, setFormName] = useState('');
  const [formAccessKey, setFormAccessKey] = useState('');
  const [formSecretKey, setFormSecretKey] = useState('');
  const [formRegion, setFormRegion] = useState('ap-southeast-1');
  const [isCustomRegion, setIsCustomRegion] = useState(false);
  const [isRegionDropdownOpen, setIsRegionDropdownOpen] = useState(false);
  const [formEndpointUrl, setFormEndpointUrl] = useState('');
  const [showSecret, setShowSecret] = useState(false);
  const [testingConn, setTestingConn] = useState(false);
  const [testResult, setTestResult] = useState<{ ok: boolean; message: string } | null>(null);
  const [savingProfile, setSavingProfile] = useState(false);
  const csvInputRef = useRef<HTMLInputElement | null>(null);

  // Buckets & Objects
  const [awsBuckets, setAwsBuckets] = useState<S3BucketInfo[]>([]);
  const [manualBuckets, setManualBuckets] = useState<string[]>([]);
  const [isAddBucketOpen, setIsAddBucketOpen] = useState(false);
  const [newBucketInput, setNewBucketInput] = useState('');
  const [listBucketsRestricted, setListBucketsRestricted] = useState(false);
  const [loadingBuckets, setLoadingBuckets] = useState(false);
  const [selectedBucket, setSelectedBucket] = useState<string>('');
  const [prefix, setPrefix] = useState<string>('');
  const [month, setMonth] = useState<string>(getCurrentMonthYYYYMM());
  const [isMonthPickerOpen, setIsMonthPickerOpen] = useState(false);
  const [pickerYear, setPickerYear] = useState<number>(() => new Date().getFullYear());
  const [pickerViewMode, setPickerViewMode] = useState<'months' | 'years'>('months');
  const monthPickerRef = useRef<HTMLDivElement | null>(null);
  const [selectedDate, setSelectedDate] = useState<string>('');
  const [isDatePickerOpen, setIsDatePickerOpen] = useState(false);
  const [dateCalYear, setDateCalYear] = useState<number>(() => new Date().getFullYear());
  const [dateCalMonth, setDateCalMonth] = useState<number>(() => new Date().getMonth());
  const datePickerRef = useRef<HTMLDivElement | null>(null);
  const [searchQuery, setSearchQuery] = useState<string>('');

  const [folders, setFolders] = useState<S3FolderInfo[]>([]);
  const [treeChildren, setTreeChildren] = useState<Record<string, S3FolderInfo[]>>({});
  const [expandedFolders, setExpandedFolders] = useState<Set<string>>(new Set());
  const [loadingTreePrefixes, setLoadingTreePrefixes] = useState<Set<string>>(new Set());
  const [items, setItems] = useState<S3GalleryItem[]>([]);
  const [totalCount, setTotalCount] = useState<number>(0);
  const [dateCounts, setDateCounts] = useState<Record<string, number>>({});
  const [isTruncated, setIsTruncated] = useState(false);
  const [nextToken, setNextToken] = useState<string | null>(null);
  const loadMoreSentinelRef = useRef<HTMLDivElement | null>(null);
  const [loadingObjects, setLoadingObjects] = useState(false);
  const [loadingMore, setLoadingMore] = useState(false);
  const [bucketRegion, setBucketRegion] = useState<string>('');

  // Selection & Delete & Download
  const [selectedKeys, setSelectedKeys] = useState<Set<string>>(new Set());
  const [isDeleteConfirmOpen, setIsDeleteConfirmOpen] = useState(false);
  const [deleteConfirmText, setDeleteConfirmText] = useState('');
  const [deleting, setDeleting] = useState(false);
  const [downloading, setDownloading] = useState(false);

  // Upload modal
  const [isUploadModalOpen, setIsUploadModalOpen] = useState(false);
  const [uploadFiles, setUploadFiles] = useState<{ file: File; relativePath: string }[]>([]);
  const [uploadSubfolder, setUploadSubfolder] = useState('');
  const [uploading, setUploading] = useState(false);
  const uploadInputRef = useRef<HTMLInputElement | null>(null);
  const uploadFolderInputRef = useRef<HTMLInputElement | null>(null);

  // API & Token modal (Create form at top + separate Edit modal)
  const [isTokenModalOpen, setIsTokenModalOpen] = useState(false);
  const [tokens, setTokens] = useState<S3ApiToken[]>([]);
  const [loadingTokens, setLoadingTokens] = useState(false);
  const [tokName, setTokName] = useState('');
  const [tokProfileId, setTokProfileId] = useState('');
  const [tokBucket, setTokBucket] = useState('');
  const [tokBasePrefix, setTokBasePrefix] = useState('');
  const [tokAllowGet, setTokAllowGet] = useState(true);
  const [tokAllowUpload, setTokAllowUpload] = useState(true);
  const [tokAllowDelete, setTokAllowDelete] = useState(true);
  const [tokActive, setTokActive] = useState(true);
  const [savingToken, setSavingToken] = useState(false);
  const [copiedTokenId, setCopiedTokenId] = useState<string | null>(null);
  const [showApiDocs, setShowApiDocs] = useState(false);
  const [tokProfileBuckets, setTokProfileBuckets] = useState<string[]>([]);

  // Separate Edit Token modal state
  const [editingToken, setEditingToken] = useState<S3ApiToken | null>(null);
  const [editTokName, setEditTokName] = useState('');
  const [editTokProfileId, setEditTokProfileId] = useState('');
  const [editTokBucket, setEditTokBucket] = useState('');
  const [editTokBasePrefix, setEditTokBasePrefix] = useState('');
  const [editTokAllowGet, setEditTokAllowGet] = useState(true);
  const [editTokAllowUpload, setEditTokAllowUpload] = useState(true);
  const [editTokAllowDelete, setEditTokAllowDelete] = useState(true);
  const [editTokActive, setEditTokActive] = useState(true);
  const [editTokProfileBuckets, setEditTokProfileBuckets] = useState<string[]>([]);
  const [savingEditToken, setSavingEditToken] = useState(false);

  // Lightbox
  const [lightboxIndex, setLightboxIndex] = useState<number | null>(null);

  // Remote Folder Sync (SSH -> S3)
  const [isSyncModalOpen, setIsSyncModalOpen] = useState(false);
  const [syncJobs, setSyncJobs] = useState<S3SyncJob[]>([]);
  const [loadingSyncJobs, setLoadingSyncJobs] = useState(false);
  const [editingSyncId, setEditingSyncId] = useState<string | null>(null);
  const [syncName, setSyncName] = useState('');
  const [syncProfileId, setSyncProfileId] = useState('');
  const [syncBucket, setSyncBucket] = useState('');
  const [syncBasePrefix, setSyncBasePrefix] = useState('');
  const [syncSshHost, setSyncSshHost] = useState('');
  const [syncSshPort, setSyncSshPort] = useState('22');
  const [syncSshUser, setSyncSshUser] = useState('');
  const [syncSshPass, setSyncSshPass] = useState('');
  const [syncSshKey, setSyncSshKey] = useState('');
  const syncKeyFileInputRef = useRef<HTMLInputElement | null>(null);
  const [syncSourcePath, setSyncSourcePath] = useState('');
  const [syncAllowedExt, setSyncAllowedExt] = useState('');
  const [syncConcurrency, setSyncConcurrency] = useState('6');
  const [syncOverwrite, setSyncOverwrite] = useState(false);
  const [syncCron, setSyncCron] = useState('');
  const [syncIsActive, setSyncIsActive] = useState(false);
  const [savingSyncJob, setSavingSyncJob] = useState(false);
  const [testingSyncSsh, setTestingSyncSsh] = useState(false);
  const [syncLogsJobName, setSyncLogsJobName] = useState<string | null>(null);
  const [syncLogs, setSyncLogs] = useState<S3SyncLogItem[]>([]);
  const [syncLogsFilter, setSyncLogsFilter] = useState<'ALL' | 'UPLOADED' | 'SKIPPED' | 'FAILED'>('ALL');
  const [syncLogsSearch, setSyncLogsSearch] = useState('');

  const selectedProfile = useMemo(
    () => profiles.find((p) => p.id === selectedProfileId) || null,
    [profiles, selectedProfileId]
  );

  const combinedBuckets: S3BucketInfo[] = useMemo(() => {
    const map = new Map<string, S3BucketInfo>();
    for (const b of awsBuckets) {
      map.set(b.name, b);
    }
    for (const name of manualBuckets) {
      if (!map.has(name)) {
        map.set(name, { name, isManual: true });
      }
    }
    return Array.from(map.values());
  }, [awsBuckets, manualBuckets]);

  const loadProfiles = async (preferSelectId?: string) => {
    setLoadingProfiles(true);
    try {
      const res = await fetch('/api/s3/profiles');
      if (!res.ok) throw new Error(await res.text());
      const data: S3Profile[] = await res.json();
      setProfiles(data);
      if (preferSelectId && data.some((p) => p.id === preferSelectId)) {
        setSelectedProfileId(preferSelectId);
      } else if (data.length > 0 && !data.some((p) => p.id === selectedProfileId)) {
        setSelectedProfileId(data[0].id);
      } else if (data.length === 0) {
        setSelectedProfileId('');
      }
    } catch (err: any) {
      addToast({ type: 'error', title: 'Gagal memuat profile S3', message: err.message });
    } finally {
      setLoadingProfiles(false);
    }
  };

  useEffect(() => {
    loadProfiles();
  }, []);

  // Load buckets when profile changes
  useEffect(() => {
    if (!selectedProfileId) {
      setAwsBuckets([]);
      setManualBuckets([]);
      setSelectedBucket('');
      setPrefix('');
      setFolders([]);
      setTreeChildren({});
      setExpandedFolders(new Set());
      setItems([]);
      setSelectedKeys(new Set());
      setListBucketsRestricted(false);
      return;
    }

    const saved = getSavedBucketsForProfile(selectedProfileId);
    setManualBuckets(saved);
    setListBucketsRestricted(false);

    let cancelled = false;
    const fetchBuckets = async () => {
      setLoadingBuckets(true);
      setAwsBuckets([]);
      setSelectedBucket('');
      setPrefix('');
      setFolders([]);
      setTreeChildren({});
      setExpandedFolders(new Set());
      setItems([]);
      setSelectedKeys(new Set());
      try {
        const res = await fetch(`/api/s3/buckets?profileId=${encodeURIComponent(selectedProfileId)}`);
        if (!res.ok) {
          const errBody = await res.json().catch(() => ({}));
          throw new Error(errBody.error || `HTTP ${res.status}`);
        }
        const data: S3BucketInfo[] = await res.json();
        if (!cancelled) {
          setAwsBuckets(data);
        }
      } catch {
        if (!cancelled) {
          setListBucketsRestricted(true);
        }
      } finally {
        if (!cancelled) setLoadingBuckets(false);
      }
    };

    fetchBuckets();
    return () => {
      cancelled = true;
    };
  }, [selectedProfileId]);

  const handleAddManualBucket = (bucketNameRaw: string) => {
    const bName = bucketNameRaw.trim();
    if (!bName || !selectedProfileId) return;
    if (!manualBuckets.includes(bName)) {
      const next = [...manualBuckets, bName];
      setManualBuckets(next);
      saveBucketsForProfile(selectedProfileId, next);
    }
    setSelectedBucket(bName);
    setPrefix('');
    setNewBucketInput('');
    setIsAddBucketOpen(false);
  };

  const handleRemoveManualBucket = (bucketName: string) => {
    if (!selectedProfileId) return;
    const next = manualBuckets.filter((b) => b !== bucketName);
    setManualBuckets(next);
    saveBucketsForProfile(selectedProfileId, next);
    if (selectedBucket === bucketName) {
      const fallback = awsBuckets[0]?.name || next[0] || '';
      setSelectedBucket(fallback);
      setPrefix('');
    }
  };

  const fetchTreeFolderChildren = async (targetPrefix: string) => {
    if (!selectedProfileId || !selectedBucket) return;
    setLoadingTreePrefixes((prev) => {
      const next = new Set(prev);
      next.add(targetPrefix);
      return next;
    });
    try {
      const params = new URLSearchParams({
        profileId: selectedProfileId,
        bucket: selectedBucket,
        prefix: targetPrefix,
        month: 'ALL',
        date: 'ALL',
        includeSubfolders: 'false',
        maxKeys: '50',
      });
      const res = await fetch(`/api/s3/objects?${params.toString()}`);
      if (res.ok) {
        const data: S3ObjectsResponse = await res.json();
        setTreeChildren((prev) => ({
          ...prev,
          [targetPrefix]: data.folders || [],
        }));
      }
    } finally {
      setLoadingTreePrefixes((prev) => {
        const next = new Set(prev);
        next.delete(targetPrefix);
        return next;
      });
    }
  };

  const toggleFolderExpand = async (folderPrefix: string) => {
    const isExpanded = expandedFolders.has(folderPrefix);
    setExpandedFolders((prev) => {
      const next = new Set(prev);
      if (isExpanded) next.delete(folderPrefix);
      else next.add(folderPrefix);
      return next;
    });
    if (!isExpanded && !(folderPrefix in treeChildren)) {
      await fetchTreeFolderChildren(folderPrefix);
    }
  };

  const fetchObjects = async (append = false, token?: string | null, customMaxKeys = 1000) => {
    if (!selectedProfileId || !selectedBucket) return;
    if (append) {
      setLoadingMore(true);
    } else {
      setLoadingObjects(true);
      setSelectedKeys(new Set());
      setFolders([]);
      setItems([]);
      setTotalCount(0);
      setDateCounts({});
    }

    try {
      const params = new URLSearchParams({
        profileId: selectedProfileId,
        bucket: selectedBucket,
        prefix,
        month,
        date: selectedDate,
        includeSubfolders: 'false',
        maxKeys: String(customMaxKeys),
      });
      if (append && token) {
        params.set('continuationToken', token);
      }

      const res = await fetch(`/api/s3/objects?${params.toString()}`);
      if (!res.ok) {
        const errBody = await res.json().catch(() => ({}));
        throw new Error(errBody.error || `HTTP ${res.status}`);
      }
      const data: S3ObjectsResponse = await res.json();
      setBucketRegion(data.region || '');

      if (append) {
        setItems((prev) => {
          const existing = new Set(prev.map((i) => i.key));
          const merged = [...prev];
          for (const it of data.items) {
            if (!existing.has(it.key)) merged.push(it);
          }
          return merged;
        });
      } else {
        const nextFolders = data.folders || [];
        setFolders(nextFolders);
        setTreeChildren((prev) => ({
          ...prev,
          [prefix]: nextFolders,
        }));
        setItems(data.items || []);
        setTotalCount(data.totalCount ?? (data.items ? data.items.length : 0));
        setDateCounts(data.dateCounts || {});
      }
      setIsTruncated(Boolean(data.isTruncated));
      setNextToken(data.nextContinuationToken || null);
    } catch (err: any) {
      addToast({ type: 'error', title: 'Gagal memuat galeri S3', message: err.message });
    } finally {
      setLoadingObjects(false);
      setLoadingMore(false);
    }
  };

  useEffect(() => {
    setTreeChildren({});
    setExpandedFolders(new Set());
  }, [selectedProfileId, selectedBucket]);

  useEffect(() => {
    if (selectedProfileId && selectedBucket) {
      fetchObjects(false, null);
    } else {
      setFolders([]);
      setItems([]);
      setTotalCount(0);
      setDateCounts({});
      setIsTruncated(false);
      setNextToken(null);
      setBucketRegion('');
    }
  }, [selectedProfileId, selectedBucket, prefix, month, selectedDate]);

  // Infinite scroll: auto-load next 1,000 items when scrolling to bottom
  useEffect(() => {
    const el = loadMoreSentinelRef.current;
    if (!el || !isTruncated || !nextToken || loadingMore || loadingObjects) return;
    const observer = new IntersectionObserver(
      (entries) => {
        if (entries[0]?.isIntersecting && isTruncated && nextToken && !loadingMore) {
          fetchObjects(true, nextToken, 1000);
        }
      },
      { rootMargin: '250px' }
    );
    observer.observe(el);
    return () => observer.disconnect();
  }, [isTruncated, nextToken, loadingMore, loadingObjects]);

  const filteredItems = useMemo(() => {
    const q = searchQuery.trim().toLowerCase();
    const list = q
      ? items.filter(
          (item) =>
            item.fileName.toLowerCase().includes(q) ||
            item.key.toLowerCase().includes(q) ||
            item.dateKey.includes(q)
        )
      : items;
    return [...list].sort((a, b) => {
      const tA = a.lastModified ? new Date(a.lastModified).getTime() : 0;
      const tB = b.lastModified ? new Date(b.lastModified).getTime() : 0;
      return tB - tA;
    });
  }, [items, searchQuery]);

  const groupedByDate = useMemo(() => {
    const map = new Map<string, S3GalleryItem[]>();
    for (const item of filteredItems) {
      const dk = item.dateKey || 'unknown';
      if (!map.has(dk)) map.set(dk, []);
      map.get(dk)!.push(item);
    }
    return Array.from(map.entries()).sort((a, b) => b[0].localeCompare(a[0]));
  }, [filteredItems]);

  const breadcrumbs = useMemo(() => {
    if (!prefix) return [];
    const parts = prefix.split('/').filter(Boolean);
    return parts.map((part, idx) => ({
      label: part,
      prefix: parts.slice(0, idx + 1).join('/') + '/',
    }));
  }, [prefix]);

  const parentPrefix = useMemo(() => {
    if (!prefix) return '';
    const parts = prefix.split('/').filter(Boolean);
    if (parts.length <= 1) return '';
    return parts.slice(0, -1).join('/') + '/';
  }, [prefix]);

  // Profile modal handlers
  const openAddProfileModal = () => {
    setEditingProfileId(null);
    setFormName('');
    setFormAccessKey('');
    setFormSecretKey('');
    setFormRegion('ap-southeast-1');
    setIsCustomRegion(false);
    setIsRegionDropdownOpen(false);
    setFormEndpointUrl('');
    setShowSecret(false);
    setTestResult(null);
    setIsProfileModalOpen(true);
  };

  const openEditProfileModal = () => {
    if (!selectedProfile) return;
    setEditingProfileId(selectedProfile.id);
    setFormName(selectedProfile.name);
    setFormAccessKey(selectedProfile.accessKey);
    setFormSecretKey(selectedProfile.secretKey || '********');
    const reg = selectedProfile.region || 'ap-southeast-1';
    setFormRegion(reg);
    setIsCustomRegion(!COMMON_REGIONS.some((r) => r.value === reg));
    setIsRegionDropdownOpen(false);
    setFormEndpointUrl(selectedProfile.endpointUrl || '');
    setShowSecret(false);
    setTestResult(null);
    setIsProfileModalOpen(true);
  };

  const handleCsvUpload = async (e: React.ChangeEvent<HTMLInputElement>) => {
    const file = e.target.files?.[0];
    if (!file) return;
    try {
      const text = await file.text();
      const parsed = parseAwsAccessKeysCsv(text);
      if (!parsed || !parsed.accessKey || !parsed.secretKey) {
        addToast({
          type: 'error',
          title: 'CSV tidak valid',
          message: 'Pastikan file CSV memiliki kolom Access key ID dan Secret access key.',
        });
        return;
      }
      setFormAccessKey(parsed.accessKey);
      setFormSecretKey(parsed.secretKey);
      if (!formName.trim()) {
        const baseName = file.name.replace(/\.csv$/i, '').replace(/_accessKeys$/i, '');
        setFormName(baseName || 'AWS S3 Profile');
      }
      setTestResult(null);
      addToast({
        type: 'success',
        title: 'CSV berhasil dibaca',
        message: `Access Key ${parsed.accessKey.slice(0, 8)}... terisi.`,
      });
    } catch (err: any) {
      addToast({ type: 'error', title: 'Gagal membaca CSV', message: err.message });
    } finally {
      e.target.value = '';
    }
  };

  const handleTestConnection = async () => {
    setTestingConn(true);
    setTestResult(null);
    try {
      const res = await fetch('/api/s3/profiles/test', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          id: editingProfileId,
          name: formName,
          accessKey: formAccessKey.trim(),
          secretKey: formSecretKey.trim(),
          region: formRegion.trim() || 'ap-southeast-1',
          endpointUrl: formEndpointUrl.trim() || null,
        }),
      });
      const data = await res.json();
      if (!res.ok) {
        setTestResult({ ok: false, message: data.error || 'Koneksi gagal' });
      } else {
        setTestResult({
          ok: true,
          message: `Terhubung! Ditemukan ${data.bucketCount ?? 0} bucket.`,
        });
      }
    } catch (err: any) {
      setTestResult({ ok: false, message: err.message });
    } finally {
      setTestingConn(false);
    }
  };

  const handleSaveProfile = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!formName.trim() || !formAccessKey.trim()) {
      addToast({ type: 'warning', title: 'Lengkapi form', message: 'Nama profile dan Access Key wajib diisi.' });
      return;
    }
    if (!editingProfileId && (!formSecretKey.trim() || formSecretKey.trim() === '********')) {
      addToast({ type: 'warning', title: 'Secret Key kosong', message: 'Isi Secret Access Key atau upload file CSV.' });
      return;
    }

    setSavingProfile(true);
    try {
      const url = editingProfileId ? `/api/s3/profiles/${editingProfileId}` : '/api/s3/profiles';
      const method = editingProfileId ? 'PUT' : 'POST';
      const res = await fetch(url, {
        method,
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          name: formName.trim(),
          accessKey: formAccessKey.trim(),
          secretKey: formSecretKey.trim(),
          region: formRegion.trim() || 'ap-southeast-1',
          endpointUrl: formEndpointUrl.trim() || null,
        }),
      });
      const data = await res.json();
      if (!res.ok) throw new Error(data.error || `HTTP ${res.status}`);

      addToast({
        type: 'success',
        title: editingProfileId ? 'Profile diperbarui' : 'Profile S3 ditambahkan',
        message: data.name,
      });
      setIsProfileModalOpen(false);
      await loadProfiles(data.id);
    } catch (err: any) {
      addToast({ type: 'error', title: 'Gagal menyimpan profile', message: err.message });
    } finally {
      setSavingProfile(false);
    }
  };

  const handleDeleteProfile = async () => {
    if (!selectedProfile) return;
    if (!window.confirm(`Hapus profile S3 "${selectedProfile.name}"?`)) return;
    try {
      const res = await fetch(`/api/s3/profiles/${selectedProfile.id}`, { method: 'DELETE' });
      if (!res.ok) throw new Error(await res.text());
      addToast({ type: 'success', title: 'Profile dihapus', message: selectedProfile.name });
      await loadProfiles();
    } catch (err: any) {
      addToast({ type: 'error', title: 'Gagal menghapus profile', message: err.message });
    }
  };

  // Selection helpers
  const toggleSelectKey = (key: string) => {
    setSelectedKeys((prev) => {
      const next = new Set(prev);
      if (next.has(key)) next.delete(key);
      else next.add(key);
      return next;
    });
  };

  const toggleSelectDateGroup = (groupItems: S3GalleryItem[]) => {
    const allSelected = groupItems.every((it) => selectedKeys.has(it.key));
    setSelectedKeys((prev) => {
      const next = new Set(prev);
      for (const it of groupItems) {
        if (allSelected) next.delete(it.key);
        else next.add(it.key);
      }
      return next;
    });
  };

  const selectAllVisible = () => {
    setSelectedKeys(new Set(filteredItems.map((i) => i.key)));
  };

  const clearSelection = () => {
    setSelectedKeys(new Set());
  };

  const handleConfirmDelete = async () => {
    if (!selectedProfileId || !selectedBucket || selectedKeys.size === 0) return;
    if (deleteConfirmText.trim() !== 'Confirm') return;
    setDeleting(true);
    try {
      const keysToDelete = Array.from(selectedKeys);
      const res = await fetch('/api/s3/objects/delete', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          profileId: selectedProfileId,
          bucket: selectedBucket,
          keys: keysToDelete,
        }),
      });
      const data = await res.json();
      if (!res.ok) throw new Error(data.error || `HTTP ${res.status}`);

      const failedKeys = new Set((data.errors || []).map((e: any) => e.key));
      const deletedSet = new Set(keysToDelete.filter((k) => !failedKeys.has(k)));
      setItems((prev) => prev.filter((item) => !deletedSet.has(item.key)));
      setSelectedKeys(new Set());
      setIsDeleteConfirmOpen(false);
      setLightboxIndex(null);

      if (data.errors && data.errors.length > 0) {
        addToast({
          type: 'warning',
          title: `${data.deletedCount} foto dihapus, ${data.errors.length} gagal`,
          message: data.errors[0]?.message,
        });
      } else {
        addToast({
          type: 'success',
          title: `${data.deletedCount} foto berhasil dihapus`,
          message: `Dari bucket ${selectedBucket}`,
        });
      }
    } catch (err: any) {
      addToast({ type: 'error', title: 'Gagal menghapus foto', message: err.message });
    } finally {
      setDeleting(false);
    }
  };

  const triggerBlobDownload = (blob: Blob, filename: string) => {
    const url = URL.createObjectURL(blob);
    const a = document.createElement('a');
    a.href = url;
    a.download = filename;
    document.body.appendChild(a);
    a.click();
    a.remove();
    setTimeout(() => URL.revokeObjectURL(url), 1000);
  };

  const handleDownloadSingle = async (item: S3GalleryItem) => {
    if (!selectedProfileId || !selectedBucket) return;
    setDownloading(true);
    try {
      const params = new URLSearchParams({
        profileId: selectedProfileId,
        bucket: selectedBucket,
        key: item.key,
      });
      const res = await fetch(`/api/s3/objects/download?${params.toString()}`);
      if (!res.ok) {
        const errBody = await res.json().catch(() => ({}));
        throw new Error(errBody.error || `HTTP ${res.status}`);
      }
      const blob = await res.blob();
      triggerBlobDownload(blob, item.fileName || 'photo');
    } catch (err: any) {
      addToast({ type: 'error', title: 'Gagal mengunduh foto', message: err.message });
    } finally {
      setDownloading(false);
    }
  };

  const handleDownloadSelected = async () => {
    if (!selectedProfileId || !selectedBucket || selectedKeys.size === 0) return;
    if (selectedKeys.size === 1) {
      const onlyKey = Array.from(selectedKeys)[0];
      const item = items.find((i) => i.key === onlyKey);
      if (item) {
        await handleDownloadSingle(item);
        return;
      }
    }

    setDownloading(true);
    try {
      const res = await fetch('/api/s3/objects/download-zip', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          profileId: selectedProfileId,
          bucket: selectedBucket,
          keys: Array.from(selectedKeys),
        }),
      });
      if (!res.ok) throw new Error(`HTTP ${res.status}`);
      const blob = await res.blob();
      triggerBlobDownload(blob, `${selectedBucket}-photos.zip`);
      addToast({
        type: 'success',
        title: 'Download ZIP dimulai',
        message: `${selectedKeys.size} foto dikemas ke .zip`,
      });
    } catch (err: any) {
      addToast({ type: 'error', title: 'Gagal mengunduh ZIP', message: err.message });
    } finally {
      setDownloading(false);
    }
  };

  const openUploadModal = () => {
    setUploadFiles([]);
    setUploadSubfolder(prefix);
    setIsUploadModalOpen(true);
  };

  const collectDroppedFiles = async (dt: DataTransfer): Promise<{ file: File; relativePath: string }[]> => {
    const collected: { file: File; relativePath: string }[] = [];
    const readEntry = async (entry: any, basePath: string): Promise<void> => {
      if (!entry) return;
      if (entry.isFile) {
        await new Promise<void>((resolve) => {
          entry.file(
            (file: File) => {
              if (isSupportedUploadFile(file)) {
                collected.push({ file, relativePath: basePath ? `${basePath}/${file.name}` : file.name });
              }
              resolve();
            },
            () => resolve()
          );
        });
      } else if (entry.isDirectory) {
        const reader = entry.createReader();
        const readAllBatch = async (): Promise<any[]> => {
          const all: any[] = [];
          while (true) {
            const batch = await new Promise<any[]>((resolve) =>
              reader.readEntries(
                (entries: any[]) => resolve(entries || []),
                () => resolve([])
              )
            );
            if (batch.length === 0) break;
            all.push(...batch);
          }
          return all;
        };
        const entries = await readAllBatch();
        const nextBase = basePath ? `${basePath}/${entry.name}` : entry.name;
        for (const child of entries) {
          await readEntry(child, nextBase);
        }
      }
    };

    const dtItems = Array.from(dt.items || []);
    const entries = dtItems.map((it) => (it as any).webkitGetAsEntry?.()).filter(Boolean);
    if (entries.length > 0) {
      for (const ent of entries) {
        await readEntry(ent, '');
      }
    } else {
      for (const f of Array.from(dt.files || [])) {
        if (isSupportedUploadFile(f)) {
          const rel = (f as any).webkitRelativePath || f.name;
          collected.push({ file: f, relativePath: rel });
        }
      }
    }
    return collected;
  };

  const handleUploadSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!selectedProfileId || !selectedBucket || uploadFiles.length === 0) return;
    setUploading(true);
    try {
      const fd = new FormData();
      fd.append('profileId', selectedProfileId);
      fd.append('bucket', selectedBucket);
      fd.append('prefix', uploadSubfolder.trim());
      fd.append('overwrite', 'false');
      for (const item of uploadFiles) {
        fd.append('files', item.file);
        fd.append('relativePaths', item.relativePath);
      }

      const res = await fetch('/api/s3/objects/upload', {
        method: 'POST',
        body: fd,
      });
      const data = await res.json();
      if (!res.ok) throw new Error(data.error || `HTTP ${res.status}`);

      addToast({
        type: data.errors?.length ? 'warning' : 'success',
        title: `${data.uploadedCount} file berhasil diupload`,
        message: data.errors?.length
          ? `${data.errors.length} gagal: ${data.errors[0]?.message}`
          : `Ke ${selectedBucket}/${uploadSubfolder.trim()}`,
      });
      setIsUploadModalOpen(false);
      setUploadFiles([]);
      setTreeChildren({});
      await fetchObjects(false, null);
    } catch (err: any) {
      addToast({ type: 'error', title: 'Gagal upload file', message: err.message });
    } finally {
      setUploading(false);
    }
  };

  // API Tokens handlers
  const loadTokens = async () => {
    setLoadingTokens(true);
    try {
      const res = await fetch('/api/s3/tokens');
      if (!res.ok) throw new Error(await res.text());
      const data: S3ApiToken[] = await res.json();
      setTokens(data);
    } catch (err: any) {
      addToast({ type: 'error', title: 'Gagal memuat token API', message: err.message });
    } finally {
      setLoadingTokens(false);
    }
  };

  const loadBucketsForProfileList = async (profId: string): Promise<string[]> => {
    if (!profId) return [];
    try {
      const res = await fetch(`/api/s3/buckets?profileId=${encodeURIComponent(profId)}`);
      if (res.ok) {
        const list: S3BucketInfo[] = await res.json();
        return list.map((b) => b.name);
      }
    } catch {}
    return getSavedBucketsForProfile(profId);
  };

  const loadBucketsForTokenProfile = async (profId: string) => {
    if (!profId) {
      setTokProfileBuckets([]);
      return;
    }
    const names = await loadBucketsForProfileList(profId);
    setTokProfileBuckets(names);
    if (!tokBucket && names.length > 0) setTokBucket(names[0]);
  };

  const resetTokenForm = () => {
    setTokName('');
    const defProf = selectedProfileId || profiles[0]?.id || '';
    setTokProfileId(defProf);
    setTokBucket(selectedBucket || '');
    setTokBasePrefix('');
    setTokAllowGet(true);
    setTokAllowUpload(true);
    setTokAllowDelete(true);
    setTokActive(true);
    if (defProf) loadBucketsForTokenProfile(defProf);
  };

  const openTokenModal = () => {
    resetTokenForm();
    setEditingToken(null);
    setShowApiDocs(false);
    setIsTokenModalOpen(true);
    loadTokens();
  };

  const openEditTokenModal = async (tok: S3ApiToken) => {
    setEditingToken(tok);
    setEditTokName(tok.name);
    setEditTokProfileId(tok.profileId);
    setEditTokBucket(tok.bucket);
    setEditTokBasePrefix(tok.basePrefix || '');
    setEditTokAllowGet(tok.allowGet);
    setEditTokAllowUpload(tok.allowUpload);
    setEditTokAllowDelete(tok.allowDelete);
    setEditTokActive(tok.active);
    const names = await loadBucketsForProfileList(tok.profileId);
    setEditTokProfileBuckets(names);
  };

  const handleSaveToken = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!tokName.trim() || !tokProfileId || !tokBucket.trim()) {
      addToast({
        type: 'warning',
        title: 'Lengkapi form token',
        message: 'Nama token, Profile S3, dan Bucket wajib diisi.',
      });
      return;
    }
    setSavingToken(true);
    try {
      const res = await fetch('/api/s3/tokens', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          name: tokName.trim(),
          profileId: tokProfileId,
          bucket: tokBucket.trim(),
          basePrefix: tokBasePrefix.trim(),
          allowGet: tokAllowGet,
          allowUpload: tokAllowUpload,
          allowDelete: tokAllowDelete,
          active: tokActive,
        }),
      });
      const data = await res.json();
      if (!res.ok) throw new Error(data.error || `HTTP ${res.status}`);
      addToast({
        type: 'success',
        title: 'Token API S3 dibuat',
        message: data.name,
      });
      resetTokenForm();
      await loadTokens();
    } catch (err: any) {
      addToast({ type: 'error', title: 'Gagal menyimpan token', message: err.message });
    } finally {
      setSavingToken(false);
    }
  };

  const handleUpdateToken = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!editingToken) return;
    if (!editTokName.trim() || !editTokProfileId || !editTokBucket.trim()) {
      addToast({
        type: 'warning',
        title: 'Lengkapi form token',
        message: 'Nama token, Profile S3, dan Bucket wajib diisi.',
      });
      return;
    }
    setSavingEditToken(true);
    try {
      const res = await fetch(`/api/s3/tokens/${editingToken.id}`, {
        method: 'PUT',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          name: editTokName.trim(),
          profileId: editTokProfileId,
          bucket: editTokBucket.trim(),
          basePrefix: editTokBasePrefix.trim(),
          allowGet: editTokAllowGet,
          allowUpload: editTokAllowUpload,
          allowDelete: editTokAllowDelete,
          active: editTokActive,
        }),
      });
      const data = await res.json();
      if (!res.ok) throw new Error(data.error || `HTTP ${res.status}`);
      addToast({
        type: 'success',
        title: 'Token diperbarui',
        message: data.name,
      });
      setEditingToken(null);
      await loadTokens();
    } catch (err: any) {
      addToast({ type: 'error', title: 'Gagal memperbarui token', message: err.message });
    } finally {
      setSavingEditToken(false);
    }
  };

  const handleRegenerateToken = async (tok: S3ApiToken) => {
    if (!window.confirm(`Generate ulang token untuk "${tok.name}"? Token lama tidak akan berlaku lagi.`)) return;
    try {
      const res = await fetch(`/api/s3/tokens/${tok.id}?regenerate=true`, {
        method: 'PUT',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(tok),
      });
      if (!res.ok) throw new Error(await res.text());
      addToast({ type: 'success', title: 'Token berhasil di-regenerate' });
      await loadTokens();
    } catch (err: any) {
      addToast({ type: 'error', title: 'Gagal regenerate token', message: err.message });
    }
  };

  const handleDeleteToken = async (tok: S3ApiToken) => {
    if (!window.confirm(`Hapus token "${tok.name}"?`)) return;
    try {
      const res = await fetch(`/api/s3/tokens/${tok.id}`, { method: 'DELETE' });
      if (!res.ok) throw new Error(await res.text());
      addToast({ type: 'success', title: 'Token dihapus', message: tok.name });
      if (editingToken?.id === tok.id) setEditingToken(null);
      await loadTokens();
    } catch (err: any) {
      addToast({ type: 'error', title: 'Gagal menghapus token', message: err.message });
    }
  };

  const copyTokenText = async (id: string, text: string) => {
    try {
      if (navigator.clipboard && window.isSecureContext) {
        await navigator.clipboard.writeText(text);
      } else {
        const textarea = document.createElement('textarea');
        textarea.value = text;
        textarea.style.position = 'fixed';
        textarea.style.left = '-9999px';
        textarea.style.top = '0';
        document.body.appendChild(textarea);
        textarea.focus();
        textarea.select();
        const ok = document.execCommand('copy');
        document.body.removeChild(textarea);
        if (!ok) throw new Error('execCommand copy failed');
      }
      setCopiedTokenId(id);
      setTimeout(() => setCopiedTokenId(null), 1500);
    } catch {
      addToast({ type: 'error', title: 'Gagal menyalin token' });
    }
  };

  // Remote Folder Sync Handlers
  const loadSyncJobs = async (silent = false) => {
    if (!silent) setLoadingSyncJobs(true);
    try {
      const res = await fetch('/api/s3/sync-jobs');
      if (res.ok) {
        const data: S3SyncJob[] = await res.json();
        setSyncJobs(data);
      }
    } finally {
      if (!silent) setLoadingSyncJobs(false);
    }
  };

  const resetSyncForm = () => {
    setEditingSyncId(null);
    setSyncName('');
    setSyncProfileId(selectedProfileId || profiles[0]?.id || '');
    setSyncBucket(selectedBucket || '');
    setSyncBasePrefix(prefix || '');
    setSyncSshHost('');
    setSyncSshPort('22');
    setSyncSshUser('');
    setSyncSshPass('');
    setSyncSshKey('');
    setSyncSourcePath('');
    setSyncAllowedExt('');
    setSyncConcurrency('6');
    setSyncOverwrite(false);
    setSyncCron('');
    setSyncIsActive(false);
  };

  const openSyncModal = () => {
    resetSyncForm();
    setSyncLogsJobName(null);
    setIsSyncModalOpen(true);
    loadSyncJobs();
  };

  useEffect(() => {
    if (!isSyncModalOpen) return;
    const hasRunning = syncJobs.some((j) => j.status === 'RUNNING' || j.status === 'SCANNING');
    if (!hasRunning) return;
    const t = window.setInterval(() => {
      loadSyncJobs(true);
    }, 3000);
    return () => window.clearInterval(t);
  }, [isSyncModalOpen, syncJobs]);

  const handleTestSyncSsh = async () => {
    setTestingSyncSsh(true);
    try {
      const res = await fetch('/api/s3/sync-jobs/test', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          sshHost: syncSshHost,
          sshPort: Number(syncSshPort) || 22,
          sshUsername: syncSshUser,
          sshPassword: syncSshPass,
          sshKeyFile: syncSshKey,
          sourcePath: syncSourcePath,
        }),
      });
      const data = await res.json();
      if (!res.ok || !data.success) throw new Error(data.error || `HTTP ${res.status}`);
      addToast({
        type: 'success',
        title: `SSH Terhubung (${data.totalFiles} file ditemukan)`,
        message: data.sampleFiles?.length ? `Contoh: ${data.sampleFiles.slice(0, 2).join(', ')}` : 'Folder valid.',
      });
    } catch (err: any) {
      addToast({ type: 'error', title: 'Gagal koneksi SSH', message: err.message });
    } finally {
      setTestingSyncSsh(false);
    }
  };

  const handleSaveSyncJob = async (e: React.FormEvent) => {
    e.preventDefault();
    setSavingSyncJob(true);
    try {
      const url = editingSyncId ? `/api/s3/sync-jobs/${editingSyncId}` : '/api/s3/sync-jobs';
      const method = editingSyncId ? 'PUT' : 'POST';
      const res = await fetch(url, {
        method,
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          name: syncName,
          profileId: syncProfileId,
          bucket: syncBucket,
          basePrefix: syncBasePrefix,
          sshHost: syncSshHost,
          sshPort: Number(syncSshPort) || 22,
          sshUsername: syncSshUser,
          sshPassword: syncSshPass,
          sshKeyFile: syncSshKey,
          sourcePath: syncSourcePath,
          allowedExtensions: syncAllowedExt,
          concurrency: Number(syncConcurrency) || 6,
          overwrite: syncOverwrite,
          cronExpression: syncCron,
          isActive: syncIsActive,
        }),
      });
      const data = await res.json();
      if (!res.ok) throw new Error(data.error || `HTTP ${res.status}`);
      addToast({
        type: 'success',
        title: editingSyncId ? 'Sync job diperbarui' : 'Sync job dibuat',
      });
      resetSyncForm();
      await loadSyncJobs();
    } catch (err: any) {
      addToast({ type: 'error', title: 'Gagal menyimpan sync job', message: err.message });
    } finally {
      setSavingSyncJob(false);
    }
  };

  const handleRunSyncJob = async (job: S3SyncJob, retryFailed = false) => {
    try {
      const res = await fetch(`/api/s3/sync-jobs/${job.id}/run`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ retryFailed }),
      });
      const data = await res.json();
      if (!res.ok) throw new Error(data.error || `HTTP ${res.status}`);
      addToast({ type: 'success', title: `Sync "${job.name}" berjalan di background` });
      await loadSyncJobs(true);
    } catch (err: any) {
      addToast({ type: 'error', title: 'Gagal menjalankan sync', message: err.message });
    }
  };

  const handlePauseSyncJob = async (job: S3SyncJob) => {
    try {
      await fetch(`/api/s3/sync-jobs/${job.id}/pause`, { method: 'POST' });
      addToast({ type: 'info', title: `Permintaan pause dikirim ke "${job.name}"` });
      await loadSyncJobs(true);
    } catch (err: any) {
      addToast({ type: 'error', title: 'Gagal pause sync', message: err.message });
    }
  };

  const handleDeleteSyncJob = async (job: S3SyncJob) => {
    if (!window.confirm(`Hapus sync job "${job.name}" beserta riwayat checkpoint-nya?`)) return;
    await fetch(`/api/s3/sync-jobs/${job.id}`, { method: 'DELETE' });
    await loadSyncJobs();
  };

  const handleViewSyncLogs = async (job: S3SyncJob) => {
    setSyncLogsJobName(job.name);
    const res = await fetch(`/api/s3/sync-jobs/${job.id}/logs`);
    if (res.ok) {
      setSyncLogs(await res.json());
    }
  };

  const activeLightboxItem = lightboxIndex !== null ? filteredItems[lightboxIndex] : null;

  useEffect(() => {
    if (!isMonthPickerOpen && !isDatePickerOpen) return;
    const handleClickOutside = (e: MouseEvent) => {
      if (isMonthPickerOpen && monthPickerRef.current && !monthPickerRef.current.contains(e.target as Node)) {
        setIsMonthPickerOpen(false);
      }
      if (isDatePickerOpen && datePickerRef.current && !datePickerRef.current.contains(e.target as Node)) {
        setIsDatePickerOpen(false);
      }
    };
    document.addEventListener('mousedown', handleClickOutside);
    return () => document.removeEventListener('mousedown', handleClickOutside);
  }, [isMonthPickerOpen, isDatePickerOpen]);

  useEffect(() => {
    if (lightboxIndex === null) return;
    const onKeyDown = (e: KeyboardEvent) => {
      if (e.key === 'Escape') setLightboxIndex(null);
      else if (e.key === 'ArrowRight') {
        setLightboxIndex((idx) => (idx !== null && idx < filteredItems.length - 1 ? idx + 1 : idx));
      } else if (e.key === 'ArrowLeft') {
        setLightboxIndex((idx) => (idx !== null && idx > 0 ? idx - 1 : idx));
      }
    };
    window.addEventListener('keydown', onKeyDown);
    return () => window.removeEventListener('keydown', onKeyDown);
  }, [lightboxIndex, filteredItems.length]);

  return (
    <div className="h-full flex bg-bg-main text-text-main overflow-hidden">
      {/* Left S3 Sidebar */}
      {sidebarOpen && (
        <aside className="w-64 lg:w-72 shrink-0 bg-bg-panel border-r border-border-main flex flex-col overflow-hidden">
          {/* Sidebar Header */}
          <div className="h-12 px-3.5 border-b border-border-main flex items-center justify-between shrink-0">
            <div className="flex items-center gap-2">
              <div className="w-6 h-6 rounded-md bg-gradient-to-br from-amber-500 to-orange-600 flex items-center justify-center text-white shadow-xs">
                <Images className="w-3.5 h-3.5" />
              </div>
              <span className="text-xs font-bold tracking-wide uppercase text-text-main">
                S3 Explorer
              </span>
            </div>
            <button
              onClick={() => setSidebarOpen(false)}
              title="Sembunyikan S3 Sidebar"
              className="p-1 rounded-md text-text-muted hover:text-text-main hover:bg-bg-editor transition-colors"
            >
              <PanelLeftClose className="w-4 h-4" />
            </button>
          </div>

          {/* Profile Section */}
          <div className="p-3 border-b border-border-main space-y-2 shrink-0">
            <div className="flex items-center justify-between">
              <span className="text-[11px] font-semibold uppercase tracking-wider text-text-muted">
                Profile Akun
              </span>
              <div className="flex items-center gap-0.5">
                <button
                  onClick={openAddProfileModal}
                  title="Tambah Profile S3"
                  className="p-1 rounded hover:bg-bg-editor text-blue-500 transition-colors"
                >
                  <Plus className="w-3.5 h-3.5" />
                </button>
                {selectedProfile && (
                  <>
                    <button
                      onClick={openEditProfileModal}
                      title="Edit Profile S3"
                      className="p-1 rounded hover:bg-bg-editor text-text-muted hover:text-text-main transition-colors"
                    >
                      <Pencil className="w-3.5 h-3.5" />
                    </button>
                    <button
                      onClick={handleDeleteProfile}
                      title="Hapus Profile S3"
                      className="p-1 rounded hover:bg-bg-editor text-text-muted hover:text-red-500 transition-colors"
                    >
                      <Trash2 className="w-3.5 h-3.5" />
                    </button>
                  </>
                )}
              </div>
            </div>

            <select
              value={selectedProfileId}
              onChange={(e) => setSelectedProfileId(e.target.value)}
              disabled={loadingProfiles}
              className="w-full bg-bg-editor border border-border-main rounded-lg px-2.5 py-1.5 text-xs font-medium text-text-main focus:outline-none focus:border-blue-500"
            >
              {profiles.length === 0 && <option value="">Belum ada profile</option>}
              {profiles.map((p) => (
                <option key={p.id} value={p.id} className="bg-bg-panel text-text-main">
                  {p.name} ({p.region})
                </option>
              ))}
            </select>
          </div>

          {/* Buckets & Folders Tree */}
          <div className="flex-1 overflow-y-auto p-3 space-y-4">
            {/* Buckets List */}
            <div className="space-y-1.5">
              <div className="flex items-center justify-between">
                <span className="text-[11px] font-semibold uppercase tracking-wider text-text-muted">
                  Buckets {combinedBuckets.length > 0 ? `(${combinedBuckets.length})` : ''}
                </span>
                {selectedProfileId && (
                  <button
                    onClick={() => setIsAddBucketOpen((v) => !v)}
                    title="Tambah Bucket Manual"
                    className="text-[11px] font-medium text-blue-500 hover:text-blue-400 flex items-center gap-0.5"
                  >
                    <Plus className="w-3 h-3" />
                    <span>Tambah</span>
                  </button>
                )}
              </div>

              {isAddBucketOpen && (
                <form
                  onSubmit={(e) => {
                    e.preventDefault();
                    handleAddManualBucket(newBucketInput);
                  }}
                  className="flex items-center gap-1 pt-0.5 pb-1"
                >
                  <input
                    type="text"
                    value={newBucketInput}
                    onChange={(e) => setNewBucketInput(e.target.value)}
                    placeholder="Nama bucket S3..."
                    autoFocus
                    className="flex-1 min-w-0 bg-bg-editor border border-border-main rounded-md px-2 py-1 text-xs text-text-main focus:outline-none focus:border-blue-500"
                  />
                  <button
                    type="submit"
                    className="px-2 py-1 rounded-md bg-blue-600 hover:bg-blue-700 text-white text-[11px] font-semibold"
                  >
                    Simpan
                  </button>
                </form>
              )}

              {loadingBuckets ? (
                <div className="flex items-center gap-2 py-2 text-xs text-text-muted">
                  <Loader2 className="w-3.5 h-3.5 animate-spin text-blue-500" />
                  <span>Memuat bucket...</span>
                </div>
              ) : combinedBuckets.length === 0 ? (
                <div className="text-[11px] text-text-muted bg-bg-editor/60 border border-dashed border-border-main rounded-lg p-2.5 space-y-1">
                  <p>
                    {listBucketsRestricted
                      ? 'IAM tidak mengizinkan ListAllMyBuckets.'
                      : 'Belum ada bucket tersimpan.'}
                  </p>
                  <p>Klik "+ Tambah" untuk memasukkan nama bucket yang ingin dibuka.</p>
                </div>
              ) : (
                <div className="space-y-0.5">
                  {combinedBuckets.map((b) => {
                    const isActive = selectedBucket === b.name;
                    return (
                      <div
                        key={b.name}
                        className={clsx(
                          'group flex items-center justify-between rounded-lg px-2 py-1.5 text-xs cursor-pointer transition-colors',
                          isActive
                            ? 'bg-blue-500/12 text-blue-500 font-semibold'
                            : 'text-text-main hover:bg-bg-editor'
                        )}
                        onClick={() => {
                          setSelectedBucket(b.name);
                          setPrefix('');
                        }}
                      >
                        <div className="flex items-center gap-2 min-w-0">
                          <Database
                            className={clsx(
                              'w-3.5 h-3.5 shrink-0',
                              isActive ? 'text-blue-500' : 'text-amber-500'
                            )}
                          />
                          <span className="truncate">{b.name}</span>
                        </div>
                        {b.isManual && (
                          <button
                            type="button"
                            onClick={(e) => {
                              e.stopPropagation();
                              handleRemoveManualBucket(b.name);
                            }}
                            title="Hapus dari daftar"
                            className="opacity-0 group-hover:opacity-100 p-0.5 rounded hover:bg-bg-panel text-text-muted hover:text-red-500 transition-opacity"
                          >
                            <X className="w-3 h-3" />
                          </button>
                        )}
                      </div>
                    );
                  })}
                </div>
              )}
            </div>

            {/* Folders Tree for Active Bucket */}
            {selectedBucket && (
              <div className="space-y-1.5 pt-2 border-t border-border-main/60">
                <div className="flex items-center justify-between">
                  <span className="text-[11px] font-semibold uppercase tracking-wider text-text-muted">
                    Folder
                  </span>
                  {prefix && (
                    <button
                      onClick={() => setPrefix(parentPrefix)}
                      className="text-[11px] text-blue-500 hover:text-blue-400 flex items-center gap-0.5"
                    >
                      <ArrowUpLeft className="w-3 h-3" />
                      <span>Naik</span>
                    </button>
                  )}
                </div>

                <button
                  onClick={() => setPrefix('')}
                  className={clsx(
                    'w-full flex items-center gap-2 px-2 py-1.5 rounded-lg text-xs transition-colors text-left',
                    prefix === ''
                      ? 'bg-amber-500/12 text-amber-500 font-semibold'
                      : 'text-text-muted hover:text-text-main hover:bg-bg-editor'
                  )}
                >
                  <HardDrive className="w-3.5 h-3.5 shrink-0" />
                  <span className="truncate">/ (Root)</span>
                </button>

                {(() => {
                  const renderFolderTree = (parentPfx: string, depth: number): React.ReactNode => {
                    if (depth > 15) return null;
                    const children = treeChildren[parentPfx];
                    const isLoadingThis =
                      loadingTreePrefixes.has(parentPfx) ||
                      (parentPfx === prefix && loadingObjects && !children);
                    if (isLoadingThis) {
                      return (
                        <div
                          style={{ paddingLeft: `${depth * 14 + 22}px` }}
                          className="flex items-center gap-2 py-1 text-[11px] text-text-muted"
                        >
                          <Loader2 className="w-3 h-3 animate-spin" />
                          <span>Memuat subfolder...</span>
                        </div>
                      );
                    }
                    if (!children || children.length === 0) {
                      if (parentPfx === '') {
                        return (
                          <p className="px-2 py-1 text-[11px] text-text-muted/80">
                            Tidak ada subfolder di bucket ini.
                          </p>
                        );
                      }
                      return null;
                    }
                    return (
                      <div className="space-y-0.5">
                        {children
                          .filter((folder) => folder.prefix && folder.prefix !== parentPfx)
                          .map((folder) => {
                          const cachedSub = treeChildren[folder.prefix];
                          const hasSub =
                            cachedSub !== undefined
                              ? cachedSub.length > 0
                              : folder.hasSubfolders !== false;
                          const isExpanded = hasSub && expandedFolders.has(folder.prefix);
                          const isLoadingNode = loadingTreePrefixes.has(folder.prefix);
                          const isActive = prefix === folder.prefix;
                          return (
                            <div key={folder.prefix}>
                              <div
                                style={{ paddingLeft: `${depth * 14 + 4}px` }}
                                className={clsx(
                                  'w-full flex items-center gap-1 pr-2 py-1 rounded-lg text-xs transition-colors',
                                  isActive
                                    ? 'bg-amber-500/15 text-amber-500 font-semibold'
                                    : 'text-text-main hover:bg-bg-editor'
                                )}
                              >
                                {hasSub ? (
                                  <button
                                    type="button"
                                    onClick={(e) => {
                                      e.stopPropagation();
                                      toggleFolderExpand(folder.prefix);
                                    }}
                                    className="p-0.5 rounded hover:bg-bg-panel text-text-muted shrink-0"
                                    title={isExpanded ? 'Tutup subfolder' : 'Expand subfolder'}
                                  >
                                    {isLoadingNode ? (
                                      <Loader2 className="w-3 h-3 animate-spin" />
                                    ) : isExpanded ? (
                                      <ChevronDown className="w-3.5 h-3.5" />
                                    ) : (
                                      <ChevronRight className="w-3.5 h-3.5" />
                                    )}
                                  </button>
                                ) : (
                                  <span className="w-4 shrink-0" />
                                )}
                                <button
                                  type="button"
                                  onClick={() => {
                                    setPrefix(folder.prefix);
                                    if (hasSub && !expandedFolders.has(folder.prefix)) {
                                      toggleFolderExpand(folder.prefix);
                                    }
                                  }}
                                  className="flex-1 flex items-center gap-1.5 min-w-0 py-0.5 text-left"
                                  title={folder.prefix}
                                >
                                  {isExpanded || isActive ? (
                                    <FolderOpen className="w-3.5 h-3.5 text-amber-500 shrink-0" />
                                  ) : (
                                    <Folder className="w-3.5 h-3.5 text-amber-500 shrink-0" />
                                  )}
                                  <span className="truncate">{folder.name}</span>
                                </button>
                              </div>
                              {isExpanded && renderFolderTree(folder.prefix, depth + 1)}
                            </div>
                          );
                        })}
                      </div>
                    );
                  };
                  return renderFolderTree('', 0);
                })()}
              </div>
            )}
          </div>

          {/* Sidebar Footer: Folder Sync & API Token */}
          <div className="p-3 border-t border-border-main shrink-0 space-y-2">
            <button
              type="button"
              onClick={openSyncModal}
              className="w-full flex items-center justify-between gap-2 px-3 py-2 rounded-lg bg-bg-editor border border-border-main hover:border-amber-500/60 text-xs font-semibold text-text-main transition-colors"
            >
              <span className="flex items-center gap-2">
                <Server className="w-3.5 h-3.5 text-amber-500" />
                <span>Sync Folder Server (SSH)</span>
              </span>
              <ChevronRight className="w-3.5 h-3.5 text-text-muted" />
            </button>
            <button
              type="button"
              onClick={openTokenModal}
              className="w-full flex items-center justify-between gap-2 px-3 py-2 rounded-lg bg-bg-editor border border-border-main hover:border-blue-500/60 text-xs font-semibold text-text-main transition-colors"
            >
              <span className="flex items-center gap-2">
                <KeyRound className="w-3.5 h-3.5 text-blue-500" />
                <span>API & Token S3</span>
              </span>
              <ChevronRight className="w-3.5 h-3.5 text-text-muted" />
            </button>
          </div>
        </aside>
      )}

      {/* Right Main Gallery Workspace */}
      <div className="flex-1 flex flex-col min-w-0 overflow-hidden">
        {/* Single-row Clean Toolbar */}
        <div className="h-12 bg-bg-panel border-b border-border-main px-3.5 flex items-center justify-between gap-2 shrink-0">
          {/* Left: Sidebar toggle + Breadcrumb */}
          <div className="flex items-center gap-2 min-w-0 flex-1">
            {!sidebarOpen && (
              <button
                onClick={() => setSidebarOpen(true)}
                title="Tampilkan S3 Sidebar"
                className="p-1.5 rounded-lg border border-border-main bg-bg-editor text-text-muted hover:text-text-main shrink-0"
              >
                <PanelLeftOpen className="w-4 h-4" />
              </button>
            )}

            {selectedBucket ? (
              <div className="flex items-center gap-1 min-w-0 overflow-x-auto no-scrollbar text-xs">
                <button
                  onClick={() => setPrefix('')}
                  className={clsx(
                    'px-2 py-1 rounded-md font-semibold flex items-center gap-1.5 shrink-0 transition-colors',
                    prefix === ''
                      ? 'bg-blue-500/12 text-blue-500'
                      : 'text-text-muted hover:text-text-main hover:bg-bg-editor'
                  )}
                >
                  <Database className="w-3.5 h-3.5" />
                  <span>{selectedBucket}</span>
                </button>
                {breadcrumbs.map((bc, idx) => (
                  <React.Fragment key={bc.prefix}>
                    <ChevronRight className="w-3.5 h-3.5 text-text-muted shrink-0" />
                    <button
                      onClick={() => setPrefix(bc.prefix)}
                      className={clsx(
                        'px-2 py-1 rounded-md font-medium shrink-0 transition-colors',
                        idx === breadcrumbs.length - 1
                          ? 'bg-blue-500/12 text-blue-500 font-semibold'
                          : 'text-text-muted hover:text-text-main hover:bg-bg-editor'
                      )}
                    >
                      {bc.label}
                    </button>
                  </React.Fragment>
                ))}
                {bucketRegion && (
                  <span className="ml-1.5 text-[10px] px-1.5 py-0.5 rounded bg-bg-editor text-text-muted border border-border-main shrink-0">
                    {bucketRegion}
                  </span>
                )}
              </div>
            ) : (
              <div className="flex items-center gap-2 text-xs text-text-muted">
                <Images className="w-4 h-4 text-amber-500" />
                <span className="font-semibold text-text-main">S3 Gallery</span>
                <span className="hidden sm:inline">— Pilih atau buka bucket untuk mulai</span>
              </div>
            )}
          </div>

          {/* Right: Month Filter + Search + Actions */}
          <div className="flex items-center gap-1.5 shrink-0">
            {/* Custom Month & Year Picker */}
            <div ref={monthPickerRef} className="relative flex items-center gap-1 bg-bg-editor border border-border-main rounded-lg px-2 py-1">
              <button
                type="button"
                onClick={() => {
                  if (!isMonthPickerOpen) {
                    const y = month ? Number(month.split('-')[0]) : new Date().getFullYear();
                    setPickerYear(isNaN(y) ? new Date().getFullYear() : y);
                    setPickerViewMode('months');
                  }
                  setIsMonthPickerOpen((v) => !v);
                }}
                className="flex items-center gap-1.5 text-xs font-medium text-text-main hover:text-blue-500 transition-colors pr-1"
              >
                <Calendar className="w-3.5 h-3.5 text-blue-500 shrink-0" />
                <span className="whitespace-nowrap">{formatMonthLabel(month)}</span>
                <ChevronDown className={clsx('w-3.5 h-3.5 text-text-muted transition-transform', isMonthPickerOpen && 'rotate-180')} />
              </button>

              <div className="h-3.5 w-px bg-border-main mx-0.5 hidden md:block" />

              <button
                type="button"
                onClick={() => {
                  setMonth(getCurrentMonthYYYYMM());
                  setSelectedDate('');
                  setIsMonthPickerOpen(false);
                }}
                className={clsx(
                  'text-[11px] px-1.5 py-0.5 rounded transition-colors hidden md:inline-block',
                  month === getCurrentMonthYYYYMM()
                    ? 'bg-blue-500/15 text-blue-500 font-semibold'
                    : 'text-text-muted hover:text-text-main'
                )}
              >
                Bulan Ini
              </button>
              <button
                type="button"
                onClick={() => {
                  setMonth('');
                  setSelectedDate('');
                  setIsMonthPickerOpen(false);
                }}
                className={clsx(
                  'text-[11px] px-1.5 py-0.5 rounded transition-colors',
                  month === ''
                    ? 'bg-blue-500/15 text-blue-500 font-semibold'
                    : 'text-text-muted hover:text-text-main'
                )}
              >
                Semua
              </button>

              {isMonthPickerOpen && (
                <div className="absolute right-0 top-full mt-2 w-64 bg-bg-panel border border-border-main rounded-xl shadow-2xl p-3 z-50">
                  {/* Year Header */}
                  <div className="flex items-center justify-between mb-2.5">
                    <button
                      type="button"
                      onClick={() => setPickerYear((y) => y - (pickerViewMode === 'years' ? 12 : 1))}
                      className="p-1.5 rounded-lg hover:bg-bg-editor text-text-muted hover:text-text-main transition-colors"
                    >
                      <ChevronLeft className="w-4 h-4" />
                    </button>
                    <button
                      type="button"
                      onClick={() => setPickerViewMode((m) => (m === 'months' ? 'years' : 'months'))}
                      className="px-3 py-1 rounded-lg hover:bg-bg-editor text-xs font-bold text-text-main transition-colors flex items-center gap-1"
                    >
                      {pickerViewMode === 'months' ? (
                        <span>{pickerYear}</span>
                      ) : (
                        <span>{`${Math.floor(pickerYear / 12) * 12} – ${Math.floor(pickerYear / 12) * 12 + 11}`}</span>
                      )}
                      <ChevronDown className="w-3 h-3 text-text-muted" />
                    </button>
                    <button
                      type="button"
                      onClick={() => setPickerYear((y) => y + (pickerViewMode === 'years' ? 12 : 1))}
                      className="p-1.5 rounded-lg hover:bg-bg-editor text-text-muted hover:text-text-main transition-colors"
                    >
                      <ChevronRight className="w-4 h-4" />
                    </button>
                  </div>

                  {/* Months or Years Grid */}
                  {pickerViewMode === 'months' ? (
                    <div className="grid grid-cols-4 gap-1.5">
                      {MONTH_SHORT_ID.map((mLabel, idx) => {
                        const mVal = `${pickerYear}-${String(idx + 1).padStart(2, '0')}`;
                        const isSelected = month === mVal;
                        const isCurrent = getCurrentMonthYYYYMM() === mVal;
                        return (
                          <button
                            key={mLabel}
                            type="button"
                            onClick={() => {
                              setMonth(mVal);
                              setSelectedDate('');
                              setIsMonthPickerOpen(false);
                            }}
                            className={clsx(
                              'py-2 rounded-lg text-xs font-medium transition-colors',
                              isSelected
                                ? 'bg-blue-600 text-white font-semibold shadow-xs'
                                : isCurrent
                                ? 'bg-blue-500/10 text-blue-500 ring-1 ring-blue-500/40 hover:bg-blue-500/20'
                                : 'text-text-main hover:bg-bg-editor'
                            )}
                          >
                            {mLabel}
                          </button>
                        );
                      })}
                    </div>
                  ) : (
                    <div className="grid grid-cols-4 gap-1.5">
                      {Array.from({ length: 12 }, (_, i) => Math.floor(pickerYear / 12) * 12 + i).map(
                        (yr) => {
                          const isSelectedYear = pickerYear === yr;
                          const isCurrentYear = new Date().getFullYear() === yr;
                          return (
                            <button
                              key={yr}
                              type="button"
                              onClick={() => {
                                setPickerYear(yr);
                                setPickerViewMode('months');
                              }}
                              className={clsx(
                                'py-2 rounded-lg text-xs font-medium transition-colors',
                                isSelectedYear
                                  ? 'bg-blue-600 text-white font-semibold shadow-xs'
                                  : isCurrentYear
                                  ? 'bg-blue-500/10 text-blue-500 ring-1 ring-blue-500/40 hover:bg-blue-500/20'
                                  : 'text-text-main hover:bg-bg-editor'
                              )}
                            >
                              {yr}
                            </button>
                          );
                        }
                      )}
                    </div>
                  )}

                  {/* Footer */}
                  <div className="mt-3 pt-2 border-t border-border-main flex items-center justify-between">
                    <button
                      type="button"
                      onClick={() => {
                        setMonth('');
                        setSelectedDate('');
                        setIsMonthPickerOpen(false);
                      }}
                      className="text-[11px] font-medium text-text-muted hover:text-text-main px-2 py-1 rounded hover:bg-bg-editor"
                    >
                      Semua Bulan
                    </button>
                    <button
                      type="button"
                      onClick={() => {
                        setMonth(getCurrentMonthYYYYMM());
                        setSelectedDate('');
                        setIsMonthPickerOpen(false);
                      }}
                      className="text-[11px] font-semibold text-blue-500 hover:text-blue-400 px-2 py-1 rounded hover:bg-blue-500/10"
                    >
                      Bulan Ini
                    </button>
                  </div>
                </div>
              )}
            </div>

            {/* Separate Date Filter Picker */}
            <div ref={datePickerRef} className="relative flex items-center gap-1 bg-bg-editor border border-border-main rounded-lg px-2 py-1">
              <button
                type="button"
                onClick={() => {
                  if (!isDatePickerOpen) {
                    const base = selectedDate || (month ? `${month}-01` : getTodayYYYYMMDD());
                    const [y, m] = base.split('-').map(Number);
                    setDateCalYear(!isNaN(y) ? y : new Date().getFullYear());
                    setDateCalMonth(!isNaN(m) ? m - 1 : new Date().getMonth());
                  }
                  setIsDatePickerOpen((v) => !v);
                }}
                className="flex items-center gap-1.5 text-xs font-medium text-text-main hover:text-amber-500 transition-colors"
                title="Filter berdasarkan tanggal spesifik"
              >
                <Calendar className="w-3.5 h-3.5 text-amber-500 shrink-0" />
                <span className="whitespace-nowrap">
                  {selectedDate ? formatShortDateLabel(selectedDate) : 'Pilih Tanggal'}
                </span>
                <ChevronDown className={clsx('w-3.5 h-3.5 text-text-muted transition-transform', isDatePickerOpen && 'rotate-180')} />
              </button>
              {selectedDate && (
                <button
                  type="button"
                  onClick={() => setSelectedDate('')}
                  title="Reset filter tanggal"
                  className="text-text-muted hover:text-text-main pl-0.5"
                >
                  <X className="w-3 h-3" />
                </button>
              )}

              {isDatePickerOpen && (
                <div className="absolute right-0 top-full mt-2 w-72 bg-bg-panel border border-border-main rounded-xl shadow-2xl p-3 z-50">
                  <div className="flex items-center justify-between mb-2">
                    <button
                      type="button"
                      onClick={() => {
                        if (dateCalMonth === 0) {
                          setDateCalMonth(11);
                          setDateCalYear((y) => y - 1);
                        } else {
                          setDateCalMonth((m) => m - 1);
                        }
                      }}
                      className="p-1 rounded-lg hover:bg-bg-editor text-text-muted hover:text-text-main"
                    >
                      <ChevronLeft className="w-4 h-4" />
                    </button>
                    <span className="text-xs font-bold text-text-main">
                      {MONTH_FULL_ID[dateCalMonth]} {dateCalYear}
                    </span>
                    <button
                      type="button"
                      onClick={() => {
                        if (dateCalMonth === 11) {
                          setDateCalMonth(0);
                          setDateCalYear((y) => y + 1);
                        } else {
                          setDateCalMonth((m) => m + 1);
                        }
                      }}
                      className="p-1 rounded-lg hover:bg-bg-editor text-text-muted hover:text-text-main"
                    >
                      <ChevronRight className="w-4 h-4" />
                    </button>
                  </div>

                  <div className="grid grid-cols-7 gap-1 text-center text-[10px] font-semibold text-text-muted mb-1">
                    {['Sen', 'Sel', 'Rab', 'Kam', 'Jum', 'Sab', 'Min'].map((d) => (
                      <div key={d} className="py-1">{d}</div>
                    ))}
                  </div>

                  <div className="grid grid-cols-7 gap-1 text-center">
                    {(() => {
                      const firstDay = new Date(dateCalYear, dateCalMonth, 1).getDay();
                      const offset = (firstDay + 6) % 7; // Monday = 0
                      const daysInMonth = new Date(dateCalYear, dateCalMonth + 1, 0).getDate();
                      const cells: React.ReactNode[] = [];
                      for (let i = 0; i < offset; i++) {
                        cells.push(<div key={`empty-${i}`} />);
                      }
                      const todayStr = getTodayYYYYMMDD();
                      for (let day = 1; day <= daysInMonth; day++) {
                        const dateStr = `${dateCalYear}-${String(dateCalMonth + 1).padStart(2, '0')}-${String(day).padStart(2, '0')}`;
                        const isSel = selectedDate === dateStr;
                        const isToday = todayStr === dateStr;
                        cells.push(
                          <button
                            key={dateStr}
                            type="button"
                            onClick={() => {
                              setSelectedDate(dateStr);
                              setMonth(dateStr.slice(0, 7));
                              setIsDatePickerOpen(false);
                            }}
                            className={clsx(
                              'py-1.5 rounded-lg text-xs transition-colors',
                              isSel
                                ? 'bg-amber-500 text-white font-bold shadow-xs'
                                : isToday
                                ? 'bg-blue-500/15 text-blue-500 font-semibold ring-1 ring-blue-500/40'
                                : 'text-text-main hover:bg-bg-editor'
                            )}
                          >
                            {day}
                          </button>
                        );
                      }
                      return cells;
                    })()}
                  </div>

                  <div className="mt-2.5 pt-2 border-t border-border-main flex items-center justify-between">
                    <button
                      type="button"
                      onClick={() => {
                        setSelectedDate('');
                        setIsDatePickerOpen(false);
                      }}
                      className="text-[11px] font-medium text-text-muted hover:text-text-main px-2 py-1 rounded hover:bg-bg-editor"
                    >
                      Semua Tanggal
                    </button>
                    <button
                      type="button"
                      onClick={() => {
                        const t = getTodayYYYYMMDD();
                        setSelectedDate(t);
                        setMonth(t.slice(0, 7));
                        setIsDatePickerOpen(false);
                      }}
                      className="text-[11px] font-semibold text-amber-500 hover:text-amber-400 px-2 py-1 rounded hover:bg-amber-500/10"
                    >
                      Hari Ini
                    </button>
                  </div>
                </div>
              )}
            </div>

            {/* Search */}
            <div className="relative w-36 sm:w-44 lg:w-52">
              <Search className="w-3.5 h-3.5 text-text-muted absolute left-2.5 top-1/2 -translate-y-1/2" />
              <input
                type="text"
                value={searchQuery}
                onChange={(e) => setSearchQuery(e.target.value)}
                placeholder="Cari foto..."
                className="w-full bg-bg-editor border border-border-main rounded-lg pl-8 pr-6 py-1 text-xs text-text-main placeholder:text-text-muted focus:outline-none focus:border-blue-500"
              />
              {searchQuery && (
                <button
                  onClick={() => setSearchQuery('')}
                  className="absolute right-2 top-1/2 -translate-y-1/2 text-text-muted hover:text-text-main"
                >
                  <X className="w-3 h-3" />
                </button>
              )}
            </div>

            {/* Upload Foto */}
            {selectedBucket && (
              <button
                type="button"
                onClick={openUploadModal}
                title="Upload Foto ke Folder Aktif"
                className="flex items-center gap-1.5 px-2.5 py-1 rounded-lg bg-blue-600 hover:bg-blue-700 text-white text-xs font-semibold shadow-xs transition-colors"
              >
                <Upload className="w-3.5 h-3.5" />
                <span className="hidden sm:inline">Upload</span>
              </button>
            )}

            {/* Selection Actions */}
            {selectedBucket && filteredItems.length > 0 && (
              <>
                <button
                  onClick={
                    selectedKeys.size === filteredItems.length ? clearSelection : selectAllVisible
                  }
                  title={selectedKeys.size === filteredItems.length ? 'Batal Pilih Semua' : 'Pilih Semua'}
                  className="flex items-center gap-1 px-2 py-1 rounded-lg border border-border-main bg-bg-editor hover:border-blue-500/50 text-xs transition-colors"
                >
                  {selectedKeys.size === filteredItems.length ? (
                    <CheckSquare className="w-3.5 h-3.5 text-blue-500" />
                  ) : (
                    <Square className="w-3.5 h-3.5 text-text-muted" />
                  )}
                  <span className="hidden xl:inline">
                    {selectedKeys.size === filteredItems.length ? 'Batal' : 'Pilih Semua'}
                  </span>
                </button>

                {selectedKeys.size > 0 && (
                  <>
                    <button
                      onClick={() => {
                        setDeleteConfirmText('');
                        setIsDeleteConfirmOpen(true);
                      }}
                      className="flex items-center gap-1 px-2.5 py-1 rounded-lg bg-red-600 hover:bg-red-700 text-white text-xs font-semibold shadow-xs transition-colors"
                    >
                      <Trash2 className="w-3.5 h-3.5" />
                      <span>Hapus ({selectedKeys.size})</span>
                    </button>

                    <button
                      type="button"
                      onClick={handleDownloadSelected}
                      disabled={downloading}
                      title={
                        selectedKeys.size === 1
                          ? 'Download foto terpilih'
                          : 'Download foto terpilih sebagai ZIP'
                      }
                      className="flex items-center gap-1 px-2.5 py-1 rounded-lg bg-emerald-600 hover:bg-emerald-700 text-white text-xs font-semibold shadow-xs disabled:opacity-50 transition-colors"
                    >
                      {downloading ? (
                        <Loader2 className="w-3.5 h-3.5 animate-spin" />
                      ) : (
                        <Download className="w-3.5 h-3.5" />
                      )}
                      <span>Download ({selectedKeys.size})</span>
                    </button>
                  </>
                )}
              </>
            )}

            {/* API & Token shortcut (especially useful when sidebar is collapsed) */}
            {!sidebarOpen && (
              <button
                type="button"
                onClick={openTokenModal}
                title="API & Token S3"
                className="p-1.5 rounded-lg bg-bg-editor border border-border-main hover:border-blue-500/50 text-blue-500 transition-colors"
              >
                <KeyRound className="w-3.5 h-3.5" />
              </button>
            )}

            {/* Refresh */}
            <button
              onClick={() => fetchObjects(false, null)}
              disabled={!selectedProfileId || !selectedBucket || loadingObjects}
              title="Refresh Galeri"
              className="p-1.5 rounded-lg bg-bg-editor border border-border-main hover:border-blue-500/50 disabled:opacity-40 transition-colors"
            >
              <RefreshCw className={clsx('w-3.5 h-3.5', loadingObjects && 'animate-spin')} />
            </button>
          </div>
        </div>

        {/* Workspace Body */}
        <div className="flex-1 overflow-y-auto p-4 sm:p-5 space-y-5">
          {profiles.length === 0 && !loadingProfiles ? (
            <div className="h-full flex items-center justify-center">
              <div className="bg-bg-panel border border-border-main rounded-2xl p-7 max-w-md w-full text-center shadow-sm space-y-4">
                <div className="w-12 h-12 rounded-2xl bg-amber-500/15 text-amber-500 flex items-center justify-center mx-auto">
                  <Images className="w-6 h-6" />
                </div>
                <div>
                  <h3 className="text-base font-bold">Belum ada Profile Amazon S3</h3>
                  <p className="text-xs text-text-muted mt-1">
                    Tambahkan profile S3 dengan meng-upload file CSV access key dari AWS IAM atau input key secara manual.
                  </p>
                </div>
                <button
                  onClick={openAddProfileModal}
                  className="inline-flex items-center gap-2 px-4 py-2 rounded-lg bg-blue-600 hover:bg-blue-700 text-white text-xs font-semibold shadow-sm transition-colors"
                >
                  <Plus className="w-4 h-4" />
                  <span>Tambah Profile S3</span>
                </button>
              </div>
            </div>
          ) : !selectedBucket ? (
            <div className="h-full flex items-center justify-center">
              {loadingBuckets ? (
                <div className="flex items-center gap-2 text-xs text-text-muted">
                  <Loader2 className="w-4 h-4 animate-spin text-blue-500" />
                  <span>Mengambil daftar bucket dari S3...</span>
                </div>
              ) : (
                <div className="bg-bg-panel border border-border-main rounded-2xl p-6 max-w-xl w-full shadow-sm space-y-4">
                  <div className="flex items-center gap-3">
                    <div className="w-10 h-10 rounded-xl bg-amber-500/15 text-amber-500 flex items-center justify-center shrink-0">
                      <Database className="w-5 h-5" />
                    </div>
                    <div>
                      <h3 className="text-sm font-bold">
                        Pilih Bucket S3 — {selectedProfile?.name || 'Profile'}
                      </h3>
                      <p className="text-xs text-text-muted">
                        {listBucketsRestricted
                          ? 'Akun IAM ini tidak memiliki izin ListAllMyBuckets. Masukkan nama bucket secara manual untuk mulai melihat foto.'
                          : 'Klik salah satu bucket di bawah ini atau dari sidebar kiri untuk melihat daftar folder.'}
                      </p>
                    </div>
                  </div>

                  {listBucketsRestricted && (
                    <form
                      onSubmit={(e) => {
                        e.preventDefault();
                        handleAddManualBucket(newBucketInput);
                      }}
                      className="flex items-center gap-2"
                    >
                      <input
                        type="text"
                        value={newBucketInput}
                        onChange={(e) => setNewBucketInput(e.target.value)}
                        placeholder="Masukkan nama bucket..."
                        className="flex-1 bg-bg-editor border border-border-main rounded-lg px-3 py-2 text-xs text-text-main focus:outline-none focus:border-blue-500"
                      />
                      <button
                        type="submit"
                        className="px-4 py-2 rounded-lg bg-blue-600 hover:bg-blue-700 text-white text-xs font-semibold transition-colors"
                      >
                        Buka Bucket
                      </button>
                    </form>
                  )}

                  {combinedBuckets.length > 0 ? (
                    <div className={clsx(listBucketsRestricted && 'pt-2 border-t border-border-main')}>
                      {listBucketsRestricted && (
                        <p className="text-[11px] font-semibold text-text-muted mb-2">
                          Bucket Tersimpan:
                        </p>
                      )}
                      <div className="grid grid-cols-1 sm:grid-cols-2 gap-2">
                        {combinedBuckets.map((b) => (
                          <button
                            key={b.name}
                            onClick={() => {
                              setSelectedBucket(b.name);
                              setPrefix('');
                            }}
                            className="group flex items-center justify-between gap-2 px-3 py-2.5 rounded-xl bg-bg-editor border border-border-main hover:border-amber-500/60 hover:bg-amber-500/5 text-xs font-medium transition-all text-left"
                          >
                            <div className="flex items-center gap-2 min-w-0">
                              <Database className="w-4 h-4 text-amber-500 shrink-0" />
                              <span className="truncate">{b.name}</span>
                            </div>
                            <ChevronRight className="w-3.5 h-3.5 text-text-muted group-hover:text-amber-500 shrink-0" />
                          </button>
                        ))}
                      </div>
                    </div>
                  ) : !listBucketsRestricted ? (
                    <p className="text-xs text-text-muted py-2">
                      Tidak ada bucket ditemukan pada akun AWS S3 ini.
                    </p>
                  ) : null}
                </div>
              )}
            </div>
          ) : loadingObjects ? (
            <div className="h-full flex flex-col items-center justify-center py-16 text-text-muted text-xs gap-2">
              <Loader2 className="w-6 h-6 animate-spin text-blue-500" />
              <span>Memuat galeri dari bucket {selectedBucket}...</span>
            </div>
          ) : (
            <>
              {/* Folder Selection View at Root (when no files directly at Root) */}
              {prefix === '' && folders.length > 0 && groupedByDate.length === 0 ? (
                <div className="space-y-4">
                  <div className="flex items-center justify-between">
                    <div>
                      <h3 className="text-sm font-bold text-text-main flex items-center gap-2">
                        <FolderOpen className="w-4 h-4 text-amber-500" />
                        <span>Pilih Folder di Bucket {selectedBucket}</span>
                      </h3>
                      <p className="text-xs text-text-muted mt-0.5">
                        Klik salah satu folder untuk melihat file yang ada tepat di dalam folder tersebut.
                      </p>
                    </div>
                  </div>

                  <div className="grid grid-cols-1 sm:grid-cols-2 md:grid-cols-3 lg:grid-cols-4 gap-3">
                    {folders.map((folder) => (
                      <button
                        key={folder.prefix}
                        onClick={() => setPrefix(folder.prefix)}
                        className="group flex items-center gap-3 p-3.5 rounded-xl bg-bg-panel border border-border-main hover:border-amber-500/60 hover:bg-amber-500/5 text-left transition-all shadow-xs"
                      >
                        <div className="w-9 h-9 rounded-lg bg-amber-500/15 text-amber-500 flex items-center justify-center shrink-0 group-hover:scale-105 transition-transform">
                          <Folder className="w-5 h-5" />
                        </div>
                        <div className="min-w-0 flex-1">
                          <p className="text-xs font-semibold text-text-main truncate">
                            {folder.name}
                          </p>
                          <p className="text-[11px] text-text-muted truncate">{folder.prefix}</p>
                        </div>
                        <ChevronRight className="w-4 h-4 text-text-muted group-hover:text-amber-500 shrink-0" />
                      </button>
                    ))}
                  </div>
                </div>
              ) : (
                <>
                  {folders.length > 0 && (
                    <div className="flex items-center gap-2 flex-wrap">
                      <span className="text-[11px] font-semibold text-text-muted uppercase tracking-wider flex items-center gap-1">
                        <FolderOpen className="w-3.5 h-3.5 text-amber-500" />
                        Folder:
                      </span>
                      {folders.map((folder) => (
                        <button
                          key={folder.prefix}
                          onClick={() => setPrefix(folder.prefix)}
                          className="flex items-center gap-1.5 px-2.5 py-1 rounded-lg bg-bg-panel border border-border-main hover:border-amber-500/60 hover:bg-amber-500/5 text-xs font-medium transition-colors"
                        >
                          <Folder className="w-3.5 h-3.5 text-amber-500 shrink-0" />
                          <span className="truncate max-w-[180px]">{folder.name}</span>
                        </button>
                      ))}
                    </div>
                  )}

                  {/* Quick Date Chip Bar */}
                  {(groupedByDate.length > 0 || selectedDate) && (
                    <div className="flex items-center gap-1.5 flex-wrap bg-bg-panel/60 border border-border-main/70 rounded-xl px-3 py-2">
                      <span className="text-[11px] font-semibold text-text-muted uppercase tracking-wider mr-1 flex items-center gap-1">
                        <Calendar className="w-3.5 h-3.5 text-amber-500" />
                        Tanggal:
                      </span>
                      <button
                        type="button"
                        onClick={() => setSelectedDate('')}
                        className={clsx(
                          'px-2.5 py-1 rounded-lg text-xs font-medium transition-colors border',
                          !selectedDate
                            ? 'bg-blue-600 text-white border-blue-600 font-semibold shadow-xs'
                            : 'bg-bg-editor border-border-main text-text-muted hover:text-text-main'
                        )}
                      >
                        Semua Tanggal ({searchQuery.trim() ? filteredItems.length : Math.max(totalCount, filteredItems.length)})
                      </button>
                      {groupedByDate.map(([dk, gItems]) => (
                        <button
                          key={dk}
                          type="button"
                          onClick={() => setSelectedDate(selectedDate === dk ? '' : dk)}
                          className={clsx(
                            'px-2.5 py-1 rounded-lg text-xs font-medium transition-colors border',
                            selectedDate === dk
                              ? 'bg-amber-500 text-white border-amber-500 font-semibold shadow-xs'
                              : 'bg-bg-editor border-border-main text-text-main hover:border-amber-500/50'
                          )}
                        >
                          {formatShortDateLabel(dk)} ({searchQuery.trim() ? gItems.length : (dateCounts[dk] ?? gItems.length)})
                        </button>
                      ))}
                    </div>
                  )}

                  {/* Empty state */}
                  {groupedByDate.length === 0 ? (
                <div className="border border-dashed border-border-main rounded-2xl py-16 px-4 text-center bg-bg-panel/40">
                  <Images className="w-10 h-10 text-text-muted/40 mx-auto mb-3" />
                  <p className="text-sm font-semibold text-text-main mb-1">
                    Tidak ada file ditemukan
                  </p>
                  <p className="text-xs text-text-muted max-w-md mx-auto">
                    {month
                      ? `Tidak ada file pada bulan ${month} di lokasi ini. Coba pilih bulan lain atau klik "Semua".`
                      : 'Tidak ada file di folder ini.'}
                  </p>
                </div>
              ) : (
                groupedByDate.map(([dateKey, groupItems]) => {
                  const allGroupSelected = groupItems.every((it) => selectedKeys.has(it.key));
                  const groupSelectedCount = groupItems.filter((it) => selectedKeys.has(it.key)).length;
                  return (
                    <section key={dateKey} className="space-y-3">
                      {/* Date Group Header */}
                      <div className="flex items-center justify-between sticky -top-4 sm:-top-5 z-20 bg-bg-panel -mx-4 sm:-mx-5 px-4 sm:px-5 py-2.5 border-b border-border-main shadow-xs">
                        <div className="flex items-center gap-2">
                          <Calendar className="w-4 h-4 text-blue-500" />
                          <h3 className="text-xs sm:text-sm font-bold text-text-main">
                            {formatDateHeading(dateKey)}
                          </h3>
                          <span className="text-[11px] px-2 py-0.5 rounded-full bg-bg-panel border border-border-main text-text-muted">
                            {searchQuery.trim() ? groupItems.length : (dateCounts[dateKey] ?? groupItems.length)} file
                          </span>
                          {groupSelectedCount > 0 && (
                            <span className="text-[11px] px-2 py-0.5 rounded-full bg-blue-500/15 text-blue-500 font-semibold">
                              {groupSelectedCount} dipilih
                            </span>
                          )}
                        </div>
                        <button
                          onClick={() => toggleSelectDateGroup(groupItems)}
                          className="text-[11px] font-medium px-2.5 py-1 rounded-md border border-border-main bg-bg-panel hover:border-blue-500/50 text-text-muted hover:text-text-main flex items-center gap-1 transition-colors"
                        >
                          {allGroupSelected ? (
                            <CheckSquare className="w-3.5 h-3.5 text-blue-500" />
                          ) : (
                            <Square className="w-3.5 h-3.5" />
                          )}
                          <span>{allGroupSelected ? 'Batal tanggal ini' : 'Pilih tanggal ini'}</span>
                        </button>
                      </div>

                      {/* Photo Grid */}
                      <div className="grid grid-cols-2 sm:grid-cols-3 md:grid-cols-4 lg:grid-cols-5 xl:grid-cols-6 gap-3">
                        {groupItems.map((item) => {
                          const isSelected = selectedKeys.has(item.key);
                          const globalIdx = filteredItems.findIndex((x) => x.key === item.key);
                          return (
                            <div
                              key={item.key}
                              className={clsx(
                                'group relative rounded-xl overflow-hidden border bg-bg-panel transition-all shadow-xs',
                                isSelected
                                  ? 'border-blue-500 ring-2 ring-blue-500/30'
                                  : 'border-border-main hover:border-blue-400/60'
                              )}
                            >
                              {/* Checkbox overlay */}
                              <button
                                type="button"
                                onClick={(e) => {
                                  e.stopPropagation();
                                  toggleSelectKey(item.key);
                                }}
                                title={isSelected ? 'Batalkan pilihan' : 'Pilih foto ini'}
                                className={clsx(
                                  'absolute top-2 left-2 z-[5] w-6 h-6 rounded-md flex items-center justify-center transition-all shadow',
                                  isSelected
                                    ? 'bg-blue-600 text-white'
                                    : 'bg-black/50 text-white/90 opacity-85 group-hover:opacity-100 hover:bg-black/70'
                                )}
                              >
                                {isSelected ? (
                                  <CheckSquare className="w-4 h-4" />
                                ) : (
                                  <Square className="w-4 h-4" />
                                )}
                              </button>

                              {/* File / Image Preview */}
                              <div
                                onClick={() => setLightboxIndex(globalIdx)}
                                className="aspect-square bg-bg-editor cursor-pointer overflow-hidden relative"
                              >
                                {(() => {
                                  const kind = getFileKind(item.fileName, item.fileType);
                                  if (kind === 'image') {
                                    return (
                                      <img
                                        src={item.url}
                                        alt={item.fileName}
                                        loading="lazy"
                                        className="w-full h-full object-cover group-hover:scale-105 transition-transform duration-200"
                                      />
                                    );
                                  }
                                  if (kind === 'pdf') {
                                    return (
                                      <div className="w-full h-full flex flex-col items-center justify-center gap-2 bg-red-500/8 text-red-500 p-3">
                                        <FileText className="w-11 h-11" />
                                        <span className="px-2 py-0.5 rounded bg-red-500/15 text-[10px] font-bold tracking-wider">
                                          PDF
                                        </span>
                                      </div>
                                    );
                                  }
                                  if (kind === 'excel') {
                                    return (
                                      <div className="w-full h-full flex flex-col items-center justify-center gap-2 bg-emerald-500/8 text-emerald-500 p-3">
                                        <FileSpreadsheet className="w-11 h-11" />
                                        <span className="px-2 py-0.5 rounded bg-emerald-500/15 text-[10px] font-bold tracking-wider uppercase">
                                          {item.fileName.split('.').pop() || 'EXCEL'}
                                        </span>
                                      </div>
                                    );
                                  }
                                  return (
                                    <div className="w-full h-full flex flex-col items-center justify-center gap-2 bg-blue-500/8 text-blue-500 p-3">
                                      <FileText className="w-11 h-11" />
                                      <span className="px-2 py-0.5 rounded bg-blue-500/15 text-[10px] font-bold tracking-wider uppercase">
                                        {item.fileName.split('.').pop() || 'WORD'}
                                      </span>
                                    </div>
                                  );
                                })()}
                              </div>

                              {/* Metadata footer */}
                              <div className="p-2 bg-bg-panel">
                                <p
                                  className="text-[11px] font-medium text-text-main truncate"
                                  title={item.key}
                                >
                                  {item.fileName}
                                </p>
                                <div className="flex items-center justify-between text-[10px] text-text-muted mt-0.5">
                                  <span>{formatBytes(item.size)}</span>
                                  <span>
                                    {item.lastModified
                                      ? new Date(item.lastModified).toLocaleTimeString('id-ID', {
                                          hour: '2-digit',
                                          minute: '2-digit',
                                        })
                                      : ''}
                                  </span>
                                </div>
                              </div>
                            </div>
                          );
                        })}
                      </div>
                    </section>
                  );
                })
              )}

              {/* Load More Pagination + Infinite Scroll Sentinel */}
              {isTruncated && nextToken && (
                <div ref={loadMoreSentinelRef} className="flex flex-wrap items-center justify-center gap-3 pt-2 pb-6">
                  <button
                    onClick={() => fetchObjects(true, nextToken, 1000)}
                    disabled={loadingMore}
                    className="flex items-center gap-2 px-5 py-2 rounded-lg bg-bg-panel border border-border-main hover:border-blue-500 text-xs font-semibold transition-colors disabled:opacity-50"
                  >
                    {loadingMore && <Loader2 className="w-3.5 h-3.5 animate-spin" />}
                    <span>{loadingMore ? 'Memuat...' : `Muat Lebih Banyak (${items.length.toLocaleString()} / ${Math.max(totalCount, items.length).toLocaleString()})`}</span>
                  </button>
                </div>
              )}
                </>
              )}
            </>
          )}
        </div>
      </div>

      {/* Add / Edit Profile Modal */}
      {isProfileModalOpen && (
        <div className="fixed inset-0 z-50 bg-black/60 backdrop-blur-xs flex items-center justify-center p-4">
          <div className="bg-bg-panel border border-border-main rounded-2xl w-full max-w-lg shadow-2xl overflow-visible">
            <div className="px-5 py-3.5 border-b border-border-main flex items-center justify-between">
              <h3 className="text-sm font-bold">
                {editingProfileId ? 'Edit Profile Amazon S3' : 'Tambah Profile Amazon S3'}
              </h3>
              <button
                onClick={() => setIsProfileModalOpen(false)}
                className="p-1 rounded hover:bg-bg-editor text-text-muted hover:text-text-main"
              >
                <X className="w-4 h-4" />
              </button>
            </div>

            <form onSubmit={handleSaveProfile} className="p-5 space-y-4">
              {/* Upload CSV Box */}
              <div className="p-3 rounded-xl bg-blue-500/5 border border-dashed border-blue-500/40 flex items-center justify-between gap-3">
                <div className="text-xs">
                  <p className="font-semibold text-text-main">Import dari AWS IAM CSV</p>
                  <p className="text-[11px] text-text-muted">
                    Upload file <code>*_accessKeys.csv</code> untuk mengisi Access & Secret Key otomatis.
                  </p>
                </div>
                <input
                  ref={csvInputRef}
                  type="file"
                  accept=".csv,.txt"
                  onChange={handleCsvUpload}
                  className="hidden"
                />
                <button
                  type="button"
                  onClick={() => csvInputRef.current?.click()}
                  className="shrink-0 flex items-center gap-1.5 px-3 py-1.5 rounded-lg bg-blue-600 hover:bg-blue-700 text-white text-xs font-semibold transition-colors"
                >
                  <Upload className="w-3.5 h-3.5" />
                  <span>Upload CSV</span>
                </button>
              </div>

              <div className="space-y-3">
                <div>
                  <label className="block text-xs font-medium text-text-muted mb-1">
                    Nama Profile
                  </label>
                  <input
                    type="text"
                    value={formName}
                    onChange={(e) => setFormName(e.target.value)}
                    placeholder="Contoh: AWS Production"
                    required
                    className="w-full bg-bg-editor border border-border-main rounded-lg px-3 py-2 text-xs text-text-main focus:outline-none focus:border-blue-500"
                  />
                </div>

                <div>
                  <label className="block text-xs font-medium text-text-muted mb-1">
                    Access Key ID
                  </label>
                  <input
                    type="text"
                    value={formAccessKey}
                    onChange={(e) => {
                      setFormAccessKey(e.target.value);
                      setTestResult(null);
                    }}
                    placeholder="AKIA..."
                    required
                    className="w-full bg-bg-editor border border-border-main rounded-lg px-3 py-2 text-xs font-mono text-text-main focus:outline-none focus:border-blue-500"
                  />
                </div>

                <div>
                  <label className="block text-xs font-medium text-text-muted mb-1">
                    Secret Access Key
                  </label>
                  <div className="relative">
                    <input
                      type={showSecret ? 'text' : 'password'}
                      value={formSecretKey}
                      onChange={(e) => {
                        setFormSecretKey(e.target.value);
                        setTestResult(null);
                      }}
                      placeholder={
                        editingProfileId
                          ? 'Biarkan ******** jika tidak ingin mengubah secret'
                          : 'Masukkan Secret Access Key'
                      }
                      className="w-full bg-bg-editor border border-border-main rounded-lg px-3 py-2 pr-9 text-xs font-mono text-text-main focus:outline-none focus:border-blue-500"
                    />
                    <button
                      type="button"
                      onClick={() => setShowSecret((v) => !v)}
                      className="absolute right-2.5 top-1/2 -translate-y-1/2 text-text-muted hover:text-text-main"
                    >
                      {showSecret ? <EyeOff className="w-4 h-4" /> : <Eye className="w-4 h-4" />}
                    </button>
                  </div>
                </div>

                <div className="grid grid-cols-1 sm:grid-cols-2 gap-3">
                  <div className="relative">
                    <label className="block text-xs font-medium text-text-muted mb-1">
                      Default Region
                    </label>
                    <button
                      type="button"
                      onClick={() => setIsRegionDropdownOpen((v) => !v)}
                      className="w-full bg-bg-editor border border-border-main hover:border-blue-500/60 rounded-lg px-3 py-2 text-xs text-text-main flex items-center justify-between gap-2 transition-colors text-left"
                    >
                      <span className="truncate">
                        {isCustomRegion
                          ? 'Custom Region...'
                          : COMMON_REGIONS.find((r) => r.value === formRegion)?.label ||
                            formRegion ||
                            'Pilih region...'}
                      </span>
                      <ChevronDown
                        className={clsx(
                          'w-3.5 h-3.5 text-text-muted shrink-0 transition-transform',
                          isRegionDropdownOpen && 'rotate-180'
                        )}
                      />
                    </button>

                    {isRegionDropdownOpen && (
                      <div className="absolute left-0 right-0 bottom-full mb-1 bg-bg-panel border border-border-main rounded-xl shadow-2xl py-1 z-50 max-h-56 overflow-y-auto">
                        {COMMON_REGIONS.map((r) => {
                          const active = !isCustomRegion && formRegion === r.value;
                          return (
                            <button
                              key={r.value}
                              type="button"
                              onClick={() => {
                                setIsCustomRegion(false);
                                setFormRegion(r.value);
                                setIsRegionDropdownOpen(false);
                              }}
                              className={clsx(
                                'w-full px-3 py-1.5 text-xs text-left transition-colors',
                                active
                                  ? 'bg-blue-600 text-white font-semibold'
                                  : 'text-text-main hover:bg-bg-editor'
                              )}
                            >
                              {r.label}
                            </button>
                          );
                        })}
                        <div className="my-1 border-t border-border-main" />
                        <button
                          type="button"
                          onClick={() => {
                            setIsCustomRegion(true);
                            if (COMMON_REGIONS.some((r) => r.value === formRegion)) {
                              setFormRegion('');
                            }
                            setIsRegionDropdownOpen(false);
                          }}
                          className={clsx(
                            'w-full px-3 py-1.5 text-xs text-left transition-colors',
                            isCustomRegion
                              ? 'bg-blue-600 text-white font-semibold'
                              : 'text-blue-500 hover:bg-bg-editor font-medium'
                          )}
                        >
                          Custom Region...
                        </button>
                      </div>
                    )}

                    {isCustomRegion && (
                      <input
                        type="text"
                        value={formRegion}
                        onChange={(e) => setFormRegion(e.target.value)}
                        placeholder="Masukkan kode region (mis. ap-south-1)"
                        autoFocus
                        className="mt-1.5 w-full bg-bg-editor border border-border-main rounded-lg px-3 py-1.5 text-xs font-mono text-text-main focus:outline-none focus:border-blue-500"
                      />
                    )}
                  </div>

                  <div>
                    <label className="block text-xs font-medium text-text-muted mb-1">
                      Endpoint URL (Opsional)
                    </label>
                    <input
                      type="text"
                      value={formEndpointUrl}
                      onChange={(e) => setFormEndpointUrl(e.target.value)}
                      placeholder="Kosongkan untuk Amazon S3"
                      className="w-full bg-bg-editor border border-border-main rounded-lg px-3 py-2 text-xs text-text-main focus:outline-none focus:border-blue-500"
                    />
                    <p className="text-[10px] text-text-muted mt-1">
                      Isi hanya untuk MinIO / R2 / S3-compatible.
                    </p>
                  </div>
                </div>
              </div>

              {testResult && (
                <div
                  className={clsx(
                    'px-3 py-2 rounded-lg text-xs border',
                    testResult.ok
                      ? 'bg-emerald-500/10 border-emerald-500/40 text-emerald-500'
                      : 'bg-red-500/10 border-red-500/40 text-red-500'
                  )}
                >
                  {testResult.message}
                </div>
              )}

              <div className="pt-2 flex items-center justify-between gap-2 border-t border-border-main">
                <button
                  type="button"
                  onClick={handleTestConnection}
                  disabled={testingConn}
                  className="flex items-center gap-1.5 px-3 py-2 rounded-lg border border-border-main bg-bg-editor hover:border-blue-500 text-xs font-medium disabled:opacity-50 transition-colors"
                >
                  {testingConn ? (
                    <Loader2 className="w-3.5 h-3.5 animate-spin" />
                  ) : (
                    <PlugZap className="w-3.5 h-3.5 text-amber-500" />
                  )}
                  <span>Test Koneksi</span>
                </button>

                <div className="flex items-center gap-2">
                  <button
                    type="button"
                    onClick={() => setIsProfileModalOpen(false)}
                    className="px-3 py-2 rounded-lg text-xs font-medium text-text-muted hover:text-text-main"
                  >
                    Batal
                  </button>
                  <button
                    type="submit"
                    disabled={savingProfile}
                    className="flex items-center gap-1.5 px-4 py-2 rounded-lg bg-blue-600 hover:bg-blue-700 text-white text-xs font-semibold disabled:opacity-50 transition-colors"
                  >
                    {savingProfile && <Loader2 className="w-3.5 h-3.5 animate-spin" />}
                    <span>Simpan Profile</span>
                  </button>
                </div>
              </div>
            </form>
          </div>
        </div>
      )}

      {/* Delete Confirmation Modal */}
      {isDeleteConfirmOpen && (
        <div className="fixed inset-0 z-[60] bg-black/60 backdrop-blur-xs flex items-center justify-center p-4">
          <div className="bg-bg-panel border border-border-main rounded-2xl w-full max-w-md shadow-2xl p-5 space-y-4">
            <div className="flex items-start gap-3">
              <div className="w-10 h-10 rounded-full bg-red-500/15 text-red-500 flex items-center justify-center shrink-0">
                <AlertTriangle className="w-5 h-5" />
              </div>
              <div>
                <h3 className="text-sm font-bold text-text-main">
                  Hapus {selectedKeys.size} Foto dari S3?
                </h3>
                <p className="text-xs text-text-muted mt-1">
                  File akan dihapus permanen dari bucket <strong>{selectedBucket}</strong> dan tidak bisa dikembalikan.
                </p>
              </div>
            </div>

            <div className="max-h-36 overflow-y-auto bg-bg-editor border border-border-main rounded-lg p-2.5 space-y-1 text-[11px] font-mono text-text-muted">
              {Array.from(selectedKeys)
                .slice(0, 20)
                .map((k) => (
                  <div key={k} className="truncate">
                    • {k}
                  </div>
                ))}
              {selectedKeys.size > 20 && (
                <div className="text-text-main font-semibold">
                  ...dan {selectedKeys.size - 20} file lainnya
                </div>
              )}
            </div>

            <div>
              <label className="block text-xs text-text-muted mb-1.5">
                Ketik{' '}
                <code className="px-1.5 py-0.5 rounded bg-red-500/10 text-red-500 font-bold">
                  Confirm
                </code>{' '}
                untuk melanjutkan penghapusan:
              </label>
              <input
                type="text"
                value={deleteConfirmText}
                onChange={(e) => setDeleteConfirmText(e.target.value)}
                placeholder="Confirm"
                autoFocus
                className="w-full bg-bg-editor border border-border-main rounded-lg px-3 py-2 text-xs font-mono text-text-main focus:outline-none focus:border-red-500"
              />
            </div>

            <div className="flex justify-end gap-2 pt-1">
              <button
                type="button"
                onClick={() => {
                  setDeleteConfirmText('');
                  setIsDeleteConfirmOpen(false);
                }}
                disabled={deleting}
                className="px-3.5 py-2 rounded-lg text-xs font-medium border border-border-main hover:bg-bg-editor"
              >
                Batal
              </button>
              <button
                type="button"
                onClick={handleConfirmDelete}
                disabled={deleting || deleteConfirmText.trim() !== 'Confirm'}
                className="flex items-center gap-1.5 px-4 py-2 rounded-lg bg-red-600 hover:bg-red-700 text-white text-xs font-semibold disabled:opacity-40 disabled:cursor-not-allowed"
              >
                {deleting && <Loader2 className="w-3.5 h-3.5 animate-spin" />}
                <span>Ya, Hapus Permanen</span>
              </button>
            </div>
          </div>
        </div>
      )}

      {/* Lightbox Modal */}
      {activeLightboxItem && lightboxIndex !== null && (
        <div
          className="fixed inset-0 z-50 bg-black/90 flex flex-col"
          onClick={() => setLightboxIndex(null)}
        >
          {/* Lightbox Top Bar */}
          <div
            className="px-4 py-3 flex items-center justify-between text-white bg-black/40"
            onClick={(e) => e.stopPropagation()}
          >
            <div className="min-w-0">
              <p className="text-sm font-semibold truncate">{activeLightboxItem.fileName}</p>
              <p className="text-[11px] text-white/70 truncate">
                {activeLightboxItem.key} • {formatBytes(activeLightboxItem.size)} •{' '}
                {formatDateTime(activeLightboxItem.lastModified)}
              </p>
            </div>
            <div className="flex items-center gap-2 shrink-0">
              <button
                type="button"
                onClick={() => {
                  setSelectedKeys(new Set([activeLightboxItem.key]));
                  setDeleteConfirmText('');
                  setIsDeleteConfirmOpen(true);
                }}
                className="flex items-center gap-1.5 px-3 py-1.5 rounded-lg bg-red-600 hover:bg-red-700 text-xs font-medium"
              >
                <Trash2 className="w-3.5 h-3.5" />
                <span>Hapus</span>
              </button>
              <a
                href={activeLightboxItem.url}
                target="_blank"
                rel="noopener noreferrer"
                className="flex items-center gap-1.5 px-3 py-1.5 rounded-lg bg-white/10 hover:bg-white/20 text-xs font-medium"
              >
                <ExternalLink className="w-3.5 h-3.5" />
                <span>Buka Tab Baru</span>
              </a>
              <button
                type="button"
                onClick={() => handleDownloadSingle(activeLightboxItem)}
                disabled={downloading}
                className="flex items-center gap-1.5 px-3 py-1.5 rounded-lg bg-emerald-600 hover:bg-emerald-700 text-xs font-medium disabled:opacity-50"
              >
                {downloading ? (
                  <Loader2 className="w-3.5 h-3.5 animate-spin" />
                ) : (
                  <Download className="w-3.5 h-3.5" />
                )}
                <span>Download</span>
              </button>
              <button
                onClick={() => setLightboxIndex(null)}
                className="p-1.5 rounded-lg bg-white/10 hover:bg-white/20"
              >
                <X className="w-5 h-5" />
              </button>
            </div>
          </div>

          {/* Lightbox Image Area */}
          <div className="flex-1 relative flex items-center justify-center p-4 overflow-hidden">
            {lightboxIndex > 0 && (
              <button
                onClick={(e) => {
                  e.stopPropagation();
                  setLightboxIndex(lightboxIndex - 1);
                }}
                className="absolute left-4 z-10 p-2.5 rounded-full bg-black/60 hover:bg-black/80 text-white transition-colors"
              >
                <ChevronLeft className="w-6 h-6" />
              </button>
            )}

            {(() => {
              const kind = getFileKind(activeLightboxItem.fileName, activeLightboxItem.fileType);
              if (kind === 'image') {
                return (
                  <img
                    src={activeLightboxItem.url}
                    alt={activeLightboxItem.fileName}
                    onClick={(e) => e.stopPropagation()}
                    className="max-w-full max-h-full object-contain rounded-lg shadow-2xl"
                  />
                );
              }
              if (kind === 'pdf') {
                return (
                  <iframe
                    src={activeLightboxItem.url}
                    title={activeLightboxItem.fileName}
                    onClick={(e) => e.stopPropagation()}
                    className="w-full h-full max-w-5xl rounded-lg bg-white shadow-2xl"
                  />
                );
              }
              return (
                <div
                  onClick={(e) => e.stopPropagation()}
                  className="bg-bg-panel border border-border-main rounded-2xl p-8 max-w-md w-full text-center space-y-4 shadow-2xl"
                >
                  <div className="w-16 h-16 rounded-2xl mx-auto flex items-center justify-center bg-bg-editor">
                    {kind === 'excel' ? (
                      <FileSpreadsheet className="w-9 h-9 text-emerald-500" />
                    ) : (
                      <FileText className="w-9 h-9 text-blue-500" />
                    )}
                  </div>
                  <div>
                    <p className="text-sm font-bold text-text-main break-all">
                      {activeLightboxItem.fileName}
                    </p>
                    <p className="text-xs text-text-muted mt-1">
                      {formatBytes(activeLightboxItem.size)} • Dokumen{' '}
                      {kind === 'excel' ? 'Excel' : 'Word'}
                    </p>
                  </div>
                  <div className="flex items-center justify-center gap-2 pt-2">
                    <button
                      type="button"
                      onClick={() => handleDownloadSingle(activeLightboxItem)}
                      disabled={downloading}
                      className="flex items-center gap-1.5 px-4 py-2 rounded-lg bg-emerald-600 hover:bg-emerald-700 text-white text-xs font-semibold"
                    >
                      <Download className="w-4 h-4" />
                      <span>Download File</span>
                    </button>
                  </div>
                </div>
              );
            })()}

            {lightboxIndex < filteredItems.length - 1 && (
              <button
                onClick={(e) => {
                  e.stopPropagation();
                  setLightboxIndex(lightboxIndex + 1);
                }}
                className="absolute right-4 z-10 p-2.5 rounded-full bg-black/60 hover:bg-black/80 text-white transition-colors"
              >
                <ChevronRight className="w-6 h-6" />
              </button>
            )}
          </div>
        </div>
      )}

      {/* Upload Foto Modal */}
      {isUploadModalOpen && (
        <div className="fixed inset-0 z-50 bg-black/60 backdrop-blur-xs flex items-center justify-center p-4">
          <div className="bg-bg-panel border border-border-main rounded-2xl w-full max-w-lg shadow-2xl overflow-hidden">
            <div className="px-5 py-3.5 border-b border-border-main flex items-center justify-between">
              <div className="flex items-center gap-2">
                <ImagePlus className="w-4 h-4 text-blue-500" />
                <h3 className="text-sm font-bold">Upload File / Folder ke S3</h3>
              </div>
              <button
                onClick={() => setIsUploadModalOpen(false)}
                className="p-1 rounded hover:bg-bg-editor text-text-muted hover:text-text-main"
              >
                <X className="w-4 h-4" />
              </button>
            </div>

            <form onSubmit={handleUploadSubmit} className="p-5 space-y-4">
              <div className="grid grid-cols-1 sm:grid-cols-2 gap-3 text-xs">
                <div>
                  <label className="block font-medium text-text-muted mb-1">Bucket Tujuan</label>
                  <div className="bg-bg-editor border border-border-main rounded-lg px-3 py-2 font-semibold text-text-main truncate">
                    {selectedBucket}
                  </div>
                </div>
                <div>
                  <label className="block font-medium text-text-muted mb-1">Folder Tujuan</label>
                  <input
                    type="text"
                    value={uploadSubfolder}
                    onChange={(e) => setUploadSubfolder(e.target.value)}
                    placeholder="Kosongkan untuk Root"
                    className="w-full bg-bg-editor border border-border-main rounded-lg px-3 py-2 text-xs text-text-main focus:outline-none focus:border-blue-500"
                  />
                </div>
              </div>

              <div
                onDragOver={(e) => e.preventDefault()}
                onDrop={async (e) => {
                  e.preventDefault();
                  const dropped = await collectDroppedFiles(e.dataTransfer);
                  if (dropped.length > 0) {
                    setUploadFiles((prev) => [...prev, ...dropped]);
                  }
                }}
                className="border-2 border-dashed border-border-main hover:border-blue-500/60 rounded-xl p-5 text-center bg-bg-editor/40 transition-colors space-y-3"
              >
                <input
                  ref={uploadInputRef}
                  type="file"
                  accept={S3_UPLOAD_ACCEPT}
                  multiple
                  onChange={(e) => {
                    const picked = Array.from(e.target.files || [])
                      .filter(isSupportedUploadFile)
                      .map((f) => ({ file: f, relativePath: f.name }));
                    if (picked.length > 0) {
                      setUploadFiles((prev) => [...prev, ...picked]);
                    }
                    e.target.value = '';
                  }}
                  className="hidden"
                />
                <input
                  ref={uploadFolderInputRef}
                  type="file"
                  multiple
                  {...({ webkitdirectory: '', directory: '' } as any)}
                  onChange={(e) => {
                    const picked = Array.from(e.target.files || [])
                      .filter(isSupportedUploadFile)
                      .map((f) => ({
                        file: f,
                        relativePath: (f as any).webkitRelativePath || f.name,
                      }));
                    if (picked.length > 0) {
                      setUploadFiles((prev) => [...prev, ...picked]);
                    }
                    e.target.value = '';
                  }}
                  className="hidden"
                />
                <Upload className="w-7 h-7 text-blue-500 mx-auto" />
                <div className="flex items-center justify-center gap-2 flex-wrap">
                  <button
                    type="button"
                    onClick={() => uploadInputRef.current?.click()}
                    className="inline-flex items-center gap-1.5 px-3 py-1.5 rounded-lg bg-blue-600 hover:bg-blue-700 text-white text-xs font-semibold"
                  >
                    <ImagePlus className="w-3.5 h-3.5" />
                    <span>Pilih File</span>
                  </button>
                  <button
                    type="button"
                    onClick={() => uploadFolderInputRef.current?.click()}
                    className="inline-flex items-center gap-1.5 px-3 py-1.5 rounded-lg bg-amber-500 hover:bg-amber-600 text-white text-xs font-semibold"
                  >
                    <FolderUp className="w-3.5 h-3.5" />
                    <span>Pilih Folder</span>
                  </button>
                </div>
                <p className="text-[11px] text-text-muted">
                  Mendukung Gambar, PDF, Excel (.xls/.xlsx/.csv), Word (.doc/.docx), atau drag &amp; drop folder langsung ke sini.
                </p>
              </div>

              {uploadFiles.length > 0 && (
                <div className="max-h-40 overflow-y-auto bg-bg-editor border border-border-main rounded-xl p-2 space-y-1">
                  {uploadFiles.map((item, idx) => (
                    <div
                      key={`${item.relativePath}-${idx}`}
                      className="flex items-center justify-between gap-2 px-2 py-1 rounded-lg hover:bg-bg-panel text-xs"
                    >
                      <span className="truncate font-medium text-text-main" title={item.relativePath}>
                        {item.relativePath}
                      </span>
                      <div className="flex items-center gap-2 shrink-0">
                        <span className="text-[10px] text-text-muted">{formatBytes(item.file.size)}</span>
                        <button
                          type="button"
                          onClick={() =>
                            setUploadFiles((prev) => prev.filter((_, i) => i !== idx))
                          }
                          className="text-text-muted hover:text-red-500"
                        >
                          <X className="w-3.5 h-3.5" />
                        </button>
                      </div>
                    </div>
                  ))}
                </div>
              )}

              <div className="flex justify-end gap-2 pt-2 border-t border-border-main">
                <button
                  type="button"
                  onClick={() => setIsUploadModalOpen(false)}
                  disabled={uploading}
                  className="px-3.5 py-2 rounded-lg text-xs font-medium text-text-muted hover:text-text-main"
                >
                  Batal
                </button>
                <button
                  type="submit"
                  disabled={uploading || uploadFiles.length === 0}
                  className="flex items-center gap-1.5 px-4 py-2 rounded-lg bg-blue-600 hover:bg-blue-700 text-white text-xs font-semibold disabled:opacity-50"
                >
                  {uploading && <Loader2 className="w-3.5 h-3.5 animate-spin" />}
                  <span>
                    {uploading ? 'Mengupload...' : `Upload (${uploadFiles.length} Foto)`}
                  </span>
                </button>
              </div>
            </form>
          </div>
        </div>
      )}

      {/* API & Token Manager Modal */}
      {isTokenModalOpen && (
        <div className="fixed inset-0 z-50 bg-black/60 backdrop-blur-xs flex items-center justify-center p-4">
          <div className="bg-bg-panel border border-border-main rounded-2xl w-full max-w-4xl max-h-[90vh] shadow-2xl flex flex-col overflow-hidden">
            <div className="px-5 py-3.5 border-b border-border-main flex items-center justify-between shrink-0">
              <div className="flex items-center gap-2">
                <KeyRound className="w-4 h-4 text-blue-500" />
                <div>
                  <h3 className="text-sm font-bold">S3 Storage API & Token</h3>
                  <p className="text-[11px] text-text-muted">
                    Buat token untuk Get, Upload (Base64), dan Delete foto dari aplikasi lain tanpa expose AWS key.
                  </p>
                </div>
              </div>
              <div className="flex items-center gap-2">
                <button
                  type="button"
                  onClick={() => setShowApiDocs((v) => !v)}
                  className={clsx(
                    'flex items-center gap-1.5 px-3 py-1.5 rounded-lg text-xs font-semibold border transition-colors',
                    showApiDocs
                      ? 'bg-blue-600 text-white border-blue-600'
                      : 'bg-bg-editor border-border-main text-text-main hover:border-blue-500'
                  )}
                >
                  <Code2 className="w-3.5 h-3.5" />
                  <span>{showApiDocs ? 'Tutup Docs API' : 'Lihat Docs API'}</span>
                </button>
                <button
                  onClick={() => setIsTokenModalOpen(false)}
                  className="p-1 rounded hover:bg-bg-editor text-text-muted hover:text-text-main"
                >
                  <X className="w-4 h-4" />
                </button>
              </div>
            </div>

            <div className="flex-1 overflow-y-auto p-5 space-y-5">
              {showApiDocs && (
                <div className="bg-bg-editor border border-border-main rounded-xl p-4 space-y-3 text-xs">
                  <div className="flex items-center justify-between">
                    <h4 className="font-bold text-text-main">
                      Panduan API S3 Storage (Base64)
                    </h4>
                    <span className="text-[11px] text-text-muted">
                      Header: <code>Authorization: Bearer &lt;TOKEN&gt;</code> atau <code>X-API-Key: &lt;TOKEN&gt;</code>
                    </span>
                  </div>

                  <div className="grid grid-cols-1 md:grid-cols-3 gap-3">
                    <div className="bg-bg-panel border border-border-main rounded-lg p-3 space-y-1.5">
                      <p className="font-bold text-blue-500">1. Upload File/Folder (JSON &amp; Multipart)</p>
                      <code className="block text-[11px] text-text-muted">
                        POST /api/s3/v1/upload
                      </code>
                      <pre className="text-[10px] bg-bg-editor p-2 rounded overflow-x-auto text-text-main">
{`// JSON (gambar, PDF, Excel, Word + subfolder):
{
  "folder": "dokumen/2026",
  "files": [
    {
      "fileName": "nota1.pdf",
      "relativePath": "sub/nota1.pdf",
      "base64": "data:application/pdf;base64,..."
    }
  ]
}
// atau multipart/form-data:
// field: folder, files, relativePaths`}
                      </pre>
                    </div>

                    <div className="bg-bg-panel border border-border-main rounded-lg p-3 space-y-1.5">
                      <p className="font-bold text-emerald-500">2. Get Foto (Return Base64)</p>
                      <code className="block text-[11px] text-text-muted">
                        POST /api/s3/v1/get (atau GET /api/s3/v1/photo?folder=...&amp;fileName=...)
                      </code>
                      <pre className="text-[10px] bg-bg-editor p-2 rounded overflow-x-auto text-text-main">
{`{
  "folder": "invoice/2026",
  "fileName": "nota1.jpg"
}
// atau multiple:
// { "files": [{ "folder": "...", "fileName": "..." }] }`}
                      </pre>
                    </div>

                    <div className="bg-bg-panel border border-border-main rounded-lg p-3 space-y-1.5">
                      <p className="font-bold text-red-500">3. Delete Foto</p>
                      <code className="block text-[11px] text-text-muted">
                        POST /api/s3/v1/delete
                      </code>
                      <pre className="text-[10px] bg-bg-editor p-2 rounded overflow-x-auto text-text-main">
{`{
  "folder": "invoice/2026",
  "fileName": "nota1.jpg"
}
// atau: { "keys": ["invoice/2026/nota1.jpg"] }`}
                      </pre>
                    </div>
                  </div>
                </div>
              )}

              {/* Create New Token Form */}
              <form
                onSubmit={handleSaveToken}
                className="bg-bg-editor/60 border border-border-main rounded-xl p-4 space-y-3"
              >
                <div className="flex items-center justify-between">
                  <h4 className="text-xs font-bold text-text-main">Buat Token API Baru</h4>
                </div>

                <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-3">
                  <div>
                    <label className="block text-[11px] font-medium text-text-muted mb-1">
                      Nama Aplikasi / Token
                    </label>
                    <input
                      type="text"
                      value={tokName}
                      onChange={(e) => setTokName(e.target.value)}
                      placeholder="Contoh: App Mobile ERP"
                      required
                      className="w-full bg-bg-panel border border-border-main rounded-lg px-2.5 py-1.5 text-xs text-text-main focus:outline-none focus:border-blue-500"
                    />
                  </div>

                  <div>
                    <label className="block text-[11px] font-medium text-text-muted mb-1">
                      Profile S3
                    </label>
                    <select
                      value={tokProfileId}
                      onChange={(e) => {
                        setTokProfileId(e.target.value);
                        setTokBucket('');
                        loadBucketsForTokenProfile(e.target.value);
                      }}
                      required
                      className="w-full bg-bg-panel border border-border-main rounded-lg px-2.5 py-1.5 text-xs text-text-main focus:outline-none focus:border-blue-500"
                    >
                      <option value="">Pilih profile...</option>
                      {profiles.map((p) => (
                        <option key={p.id} value={p.id}>
                          {p.name} ({p.region})
                        </option>
                      ))}
                    </select>
                  </div>

                  <div>
                    <label className="block text-[11px] font-medium text-text-muted mb-1">
                      Bucket S3
                    </label>
                    {tokProfileBuckets.length > 0 ? (
                      <select
                        value={tokBucket}
                        onChange={(e) => setTokBucket(e.target.value)}
                        required
                        className="w-full bg-bg-panel border border-border-main rounded-lg px-2.5 py-1.5 text-xs text-text-main focus:outline-none focus:border-blue-500"
                      >
                        <option value="">Pilih bucket...</option>
                        {tokProfileBuckets.map((b) => (
                          <option key={b} value={b}>
                            {b}
                          </option>
                        ))}
                      </select>
                    ) : (
                      <input
                        type="text"
                        value={tokBucket}
                        onChange={(e) => setTokBucket(e.target.value)}
                        placeholder="Nama bucket S3"
                        required
                        className="w-full bg-bg-panel border border-border-main rounded-lg px-2.5 py-1.5 text-xs text-text-main focus:outline-none focus:border-blue-500"
                      />
                    )}
                  </div>

                  <div>
                    <label className="block text-[11px] font-medium text-text-muted mb-1">
                      Base Folder (Opsional)
                    </label>
                    <input
                      type="text"
                      value={tokBasePrefix}
                      onChange={(e) => setTokBasePrefix(e.target.value)}
                      placeholder="Mis: erp-uploads/"
                      className="w-full bg-bg-panel border border-border-main rounded-lg px-2.5 py-1.5 text-xs text-text-main focus:outline-none focus:border-blue-500"
                    />
                  </div>
                </div>

                <div className="flex flex-wrap items-center justify-between gap-3 pt-1">
                  <div className="flex flex-wrap items-center gap-4 text-xs">
                    <label className="flex items-center gap-1.5 cursor-pointer">
                      <input
                        type="checkbox"
                        checked={tokAllowGet}
                        onChange={(e) => setTokAllowGet(e.target.checked)}
                        className="rounded border-border-main text-blue-600"
                      />
                      <span>Get (Base64)</span>
                    </label>
                    <label className="flex items-center gap-1.5 cursor-pointer">
                      <input
                        type="checkbox"
                        checked={tokAllowUpload}
                        onChange={(e) => setTokAllowUpload(e.target.checked)}
                        className="rounded border-border-main text-blue-600"
                      />
                      <span>Upload (Base64)</span>
                    </label>
                    <label className="flex items-center gap-1.5 cursor-pointer">
                      <input
                        type="checkbox"
                        checked={tokAllowDelete}
                        onChange={(e) => setTokAllowDelete(e.target.checked)}
                        className="rounded border-border-main text-blue-600"
                      />
                      <span>Delete</span>
                    </label>
                    <label className="flex items-center gap-1.5 cursor-pointer">
                      <input
                        type="checkbox"
                        checked={tokActive}
                        onChange={(e) => setTokActive(e.target.checked)}
                        className="rounded border-border-main text-emerald-600"
                      />
                      <span>Aktif</span>
                    </label>
                  </div>

                  <button
                    type="submit"
                    disabled={savingToken}
                    className="flex items-center gap-1.5 px-4 py-1.5 rounded-lg bg-blue-600 hover:bg-blue-700 text-white text-xs font-semibold disabled:opacity-50"
                  >
                    {savingToken && <Loader2 className="w-3.5 h-3.5 animate-spin" />}
                    <span>Generate Token</span>
                  </button>
                </div>
              </form>

              {/* Tokens List */}
              <div className="space-y-2">
                <h4 className="text-xs font-bold text-text-muted uppercase tracking-wider">
                  Daftar Token ({tokens.length})
                </h4>

                {loadingTokens ? (
                  <div className="py-6 text-center text-xs text-text-muted flex items-center justify-center gap-2">
                    <Loader2 className="w-4 h-4 animate-spin text-blue-500" />
                    <span>Memuat daftar token...</span>
                  </div>
                ) : tokens.length === 0 ? (
                  <div className="border border-dashed border-border-main rounded-xl py-8 text-center text-xs text-text-muted">
                    Belum ada token API S3. Buat token di form atas untuk mulai menghubungkan aplikasi lain.
                  </div>
                ) : (
                  <div className="space-y-2">
                    {tokens.map((tok) => {
                      const profName =
                        profiles.find((p) => p.id === tok.profileId)?.name || tok.profileId;
                      return (
                        <div
                          key={tok.id}
                          className="bg-bg-editor/50 border border-border-main rounded-xl p-3 flex flex-wrap items-center justify-between gap-3"
                        >
                          <div className="min-w-0 space-y-1">
                            <div className="flex items-center gap-2 flex-wrap">
                              <span className="text-xs font-bold text-text-main">{tok.name}</span>
                              <span
                                className={clsx(
                                  'text-[10px] px-1.5 py-0.5 rounded font-semibold',
                                  tok.active
                                    ? 'bg-emerald-500/15 text-emerald-500'
                                    : 'bg-red-500/15 text-red-500'
                                )}
                              >
                                {tok.active ? 'Aktif' : 'Nonaktif'}
                              </span>
                              <span className="text-[11px] text-text-muted">
                                {profName} • <strong>{tok.bucket}</strong>
                                {tok.basePrefix ? ` / ${tok.basePrefix}` : ''}
                              </span>
                            </div>

                            <div className="flex items-center gap-2 flex-wrap">
                              <code className="text-[11px] bg-bg-panel border border-border-main px-2 py-0.5 rounded font-mono text-text-main select-all">
                                {tok.token}
                              </code>
                              <button
                                type="button"
                                onClick={() => copyTokenText(tok.id, tok.token)}
                                className="flex items-center gap-1 text-[11px] px-2 py-0.5 rounded bg-bg-panel border border-border-main hover:border-blue-500 text-text-main"
                              >
                                {copiedTokenId === tok.id ? (
                                  <Check className="w-3 h-3 text-emerald-500" />
                                ) : (
                                  <Copy className="w-3 h-3" />
                                )}
                                <span>{copiedTokenId === tok.id ? 'Tersalin' : 'Copy'}</span>
                              </button>
                              <span className="text-[10px] text-text-muted">
                                Izin:{' '}
                                {[
                                  tok.allowGet && 'GET',
                                  tok.allowUpload && 'UPLOAD',
                                  tok.allowDelete && 'DELETE',
                                ]
                                  .filter(Boolean)
                                  .join(', ') || '-'}
                              </span>
                            </div>
                          </div>

                          <div className="flex items-center gap-1 shrink-0">
                            <button
                              type="button"
                              onClick={() => openEditTokenModal(tok)}
                              title="Edit Token"
                              className="p-1.5 rounded-lg hover:bg-bg-panel text-text-muted hover:text-text-main"
                            >
                              <Pencil className="w-3.5 h-3.5" />
                            </button>
                            <button
                              type="button"
                              onClick={() => handleRegenerateToken(tok)}
                              title="Regenerate Token"
                              className="p-1.5 rounded-lg hover:bg-bg-panel text-text-muted hover:text-amber-500"
                            >
                              <RotateCw className="w-3.5 h-3.5" />
                            </button>
                            <button
                              type="button"
                              onClick={() => handleDeleteToken(tok)}
                              title="Hapus Token"
                              className="p-1.5 rounded-lg hover:bg-bg-panel text-text-muted hover:text-red-500"
                            >
                              <Trash2 className="w-3.5 h-3.5" />
                            </button>
                          </div>
                        </div>
                      );
                    })}
                  </div>
                )}
              </div>
            </div>
          </div>
        </div>
      )}

      {/* Separate Edit Token Modal */}
      {editingToken && (
        <div className="fixed inset-0 z-[60] bg-black/60 backdrop-blur-sm flex items-center justify-center p-4">
          <div className="bg-bg-panel border border-border-main rounded-2xl shadow-2xl w-full max-w-lg overflow-hidden">
            <div className="px-5 py-3.5 border-b border-border-main flex items-center justify-between">
              <div className="flex items-center gap-2">
                <Pencil className="w-4 h-4 text-blue-500" />
                <h3 className="text-sm font-bold text-text-main">Edit Token API S3</h3>
              </div>
              <button
                type="button"
                onClick={() => setEditingToken(null)}
                className="p-1.5 rounded-lg hover:bg-bg-editor text-text-muted"
              >
                <X className="w-4 h-4" />
              </button>
            </div>

            <form onSubmit={handleUpdateToken} className="p-5 space-y-3.5">
              {/* Token Value with Copy */}
              <div className="bg-bg-editor/60 border border-border-main rounded-xl p-3 space-y-1.5">
                <label className="block text-[11px] font-medium text-text-muted">
                  API Key / Token
                </label>
                <div className="flex items-center gap-2">
                  <code className="flex-1 text-[11px] bg-bg-panel border border-border-main px-2.5 py-1.5 rounded-lg font-mono text-text-main select-all truncate">
                    {editingToken.token}
                  </code>
                  <button
                    type="button"
                    onClick={() => copyTokenText(editingToken.id, editingToken.token)}
                    className="flex items-center gap-1 text-xs px-3 py-1.5 rounded-lg bg-bg-panel border border-border-main hover:border-blue-500 text-text-main shrink-0"
                  >
                    {copiedTokenId === editingToken.id ? (
                      <Check className="w-3.5 h-3.5 text-emerald-500" />
                    ) : (
                      <Copy className="w-3.5 h-3.5" />
                    )}
                    <span>{copiedTokenId === editingToken.id ? 'Tersalin' : 'Copy'}</span>
                  </button>
                </div>
              </div>

              <div className="grid grid-cols-1 sm:grid-cols-2 gap-3">
                <div>
                  <label className="block text-[11px] font-medium text-text-muted mb-1">
                    Nama Aplikasi / Token
                  </label>
                  <input
                    type="text"
                    value={editTokName}
                    onChange={(e) => setEditTokName(e.target.value)}
                    required
                    className="w-full bg-bg-editor border border-border-main rounded-lg px-2.5 py-1.5 text-xs text-text-main focus:outline-none focus:border-blue-500"
                  />
                </div>

                <div>
                  <label className="block text-[11px] font-medium text-text-muted mb-1">
                    Profile S3
                  </label>
                  <select
                    value={editTokProfileId}
                    onChange={async (e) => {
                      const pid = e.target.value;
                      setEditTokProfileId(pid);
                      setEditTokBucket('');
                      const names = await loadBucketsForProfileList(pid);
                      setEditTokProfileBuckets(names);
                      if (names.length > 0) setEditTokBucket(names[0]);
                    }}
                    required
                    className="w-full bg-bg-editor border border-border-main rounded-lg px-2.5 py-1.5 text-xs text-text-main focus:outline-none focus:border-blue-500"
                  >
                    <option value="">Pilih profile...</option>
                    {profiles.map((p) => (
                      <option key={p.id} value={p.id}>
                        {p.name} ({p.region})
                      </option>
                    ))}
                  </select>
                </div>

                <div>
                  <label className="block text-[11px] font-medium text-text-muted mb-1">
                    Bucket S3
                  </label>
                  {editTokProfileBuckets.length > 0 ? (
                    <select
                      value={editTokBucket}
                      onChange={(e) => setEditTokBucket(e.target.value)}
                      required
                      className="w-full bg-bg-editor border border-border-main rounded-lg px-2.5 py-1.5 text-xs text-text-main focus:outline-none focus:border-blue-500"
                    >
                      <option value="">Pilih bucket...</option>
                      {editTokProfileBuckets.map((b) => (
                        <option key={b} value={b}>
                          {b}
                        </option>
                      ))}
                    </select>
                  ) : (
                    <input
                      type="text"
                      value={editTokBucket}
                      onChange={(e) => setEditTokBucket(e.target.value)}
                      required
                      className="w-full bg-bg-editor border border-border-main rounded-lg px-2.5 py-1.5 text-xs text-text-main focus:outline-none focus:border-blue-500"
                    />
                  )}
                </div>

                <div>
                  <label className="block text-[11px] font-medium text-text-muted mb-1">
                    Base Folder (Opsional)
                  </label>
                  <input
                    type="text"
                    value={editTokBasePrefix}
                    onChange={(e) => setEditTokBasePrefix(e.target.value)}
                    placeholder="Mis: erp-uploads/"
                    className="w-full bg-bg-editor border border-border-main rounded-lg px-2.5 py-1.5 text-xs text-text-main focus:outline-none focus:border-blue-500"
                  />
                </div>
              </div>

              <div className="flex flex-wrap items-center gap-4 text-xs pt-1">
                <label className="flex items-center gap-1.5 cursor-pointer">
                  <input
                    type="checkbox"
                    checked={editTokAllowGet}
                    onChange={(e) => setEditTokAllowGet(e.target.checked)}
                    className="rounded border-border-main text-blue-600"
                  />
                  <span>Get (Base64)</span>
                </label>
                <label className="flex items-center gap-1.5 cursor-pointer">
                  <input
                    type="checkbox"
                    checked={editTokAllowUpload}
                    onChange={(e) => setEditTokAllowUpload(e.target.checked)}
                    className="rounded border-border-main text-blue-600"
                  />
                  <span>Upload (Base64)</span>
                </label>
                <label className="flex items-center gap-1.5 cursor-pointer">
                  <input
                    type="checkbox"
                    checked={editTokAllowDelete}
                    onChange={(e) => setEditTokAllowDelete(e.target.checked)}
                    className="rounded border-border-main text-blue-600"
                  />
                  <span>Delete</span>
                </label>
                <label className="flex items-center gap-1.5 cursor-pointer">
                  <input
                    type="checkbox"
                    checked={editTokActive}
                    onChange={(e) => setEditTokActive(e.target.checked)}
                    className="rounded border-border-main text-emerald-600"
                  />
                  <span>Aktif</span>
                </label>
              </div>

              <div className="flex items-center justify-end gap-2 pt-3 border-t border-border-main">
                <button
                  type="button"
                  onClick={() => setEditingToken(null)}
                  className="px-3 py-1.5 rounded-lg text-xs font-medium bg-bg-editor border border-border-main text-text-main"
                >
                  Batal
                </button>
                <button
                  type="submit"
                  disabled={savingEditToken}
                  className="flex items-center gap-1.5 px-4 py-1.5 rounded-lg text-xs font-semibold bg-blue-600 hover:bg-blue-500 text-white disabled:opacity-50"
                >
                  {savingEditToken ? (
                    <Loader2 className="w-3.5 h-3.5 animate-spin" />
                  ) : (
                    <Check className="w-3.5 h-3.5" />
                  )}
                  <span>Simpan Perubahan</span>
                </button>
              </div>
            </form>
          </div>
        </div>
      )}

      {/* Remote Folder Sync (SSH -> S3) Modal */}
      {isSyncModalOpen && (
        <div className="fixed inset-0 z-50 bg-black/60 backdrop-blur-xs flex items-center justify-center p-4">
          <div className="bg-bg-panel border border-border-main rounded-2xl w-full max-w-5xl max-h-[90vh] shadow-2xl flex flex-col overflow-hidden">
            <div className="px-5 py-3.5 border-b border-border-main flex items-center justify-between shrink-0">
              <div className="flex items-center gap-2">
                <Server className="w-4 h-4 text-amber-500" />
                <div>
                  <h3 className="text-sm font-bold">Sync Folder Server Linux (SSH/SFTP → S3)</h3>
                  <p className="text-[11px] text-text-muted">
                    Tarik ratusan ribu file dari server lain tanpa install apa pun di server sumber. Tetap berjalan di background walau browser ditutup.
                  </p>
                </div>
              </div>
              <div className="flex items-center gap-2">
                <button
                  type="button"
                  onClick={() => loadSyncJobs()}
                  className="p-1.5 rounded-lg border border-border-main hover:bg-bg-editor text-text-muted"
                  title="Refresh Status"
                >
                  <RefreshCw className={clsx('w-3.5 h-3.5', loadingSyncJobs && 'animate-spin')} />
                </button>
                <button
                  type="button"
                  onClick={() => setIsSyncModalOpen(false)}
                  className="p-1 rounded hover:bg-bg-editor text-text-muted hover:text-text-main"
                >
                  <X className="w-4 h-4" />
                </button>
              </div>
            </div>

            <div className="flex-1 overflow-y-auto p-5 space-y-5">
              {/* Create / Edit Sync Job Form */}
              <form
                onSubmit={handleSaveSyncJob}
                className="bg-bg-editor/50 border border-border-main rounded-xl p-4 space-y-3 text-xs"
              >
                <div className="flex items-center justify-between">
                  <h4 className="font-bold text-text-main">
                    {editingSyncId ? 'Edit Sync Job' : 'Tambah Sync Job Baru'}
                  </h4>
                  {editingSyncId && (
                    <button
                      type="button"
                      onClick={resetSyncForm}
                      className="text-[11px] text-blue-500 hover:underline"
                    >
                      Batal Edit
                    </button>
                  )}
                </div>

                <div className="grid grid-cols-1 sm:grid-cols-4 gap-3">
                  <div>
                    <label className="block text-text-muted mb-1">Nama Job</label>
                    <input
                      type="text"
                      required
                      value={syncName}
                      onChange={(e) => setSyncName(e.target.value)}
                      placeholder="Sync AppServ Dokumen"
                      className="w-full bg-bg-panel border border-border-main rounded-lg px-2.5 py-1.5 text-xs"
                    />
                  </div>
                  <div>
                    <label className="block text-text-muted mb-1">S3 Profile Tujuan</label>
                    <select
                      required
                      value={syncProfileId}
                      onChange={(e) => setSyncProfileId(e.target.value)}
                      className="w-full bg-bg-panel border border-border-main rounded-lg px-2.5 py-1.5 text-xs"
                    >
                      <option value="">-- Pilih Profile --</option>
                      {profiles.map((p) => (
                        <option key={p.id} value={p.id}>
                          {p.name}
                        </option>
                      ))}
                    </select>
                  </div>
                  <div>
                    <label className="block text-text-muted mb-1">Bucket Tujuan</label>
                    <input
                      type="text"
                      required
                      value={syncBucket}
                      onChange={(e) => setSyncBucket(e.target.value)}
                      placeholder="nama-bucket"
                      className="w-full bg-bg-panel border border-border-main rounded-lg px-2.5 py-1.5 text-xs"
                    />
                  </div>
                  <div>
                    <label className="block text-text-muted mb-1">Base Prefix S3 (Opsional)</label>
                    <input
                      type="text"
                      value={syncBasePrefix}
                      onChange={(e) => setSyncBasePrefix(e.target.value)}
                      placeholder="appserv/uploads/"
                      className="w-full bg-bg-panel border border-border-main rounded-lg px-2.5 py-1.5 text-xs"
                    />
                  </div>
                </div>

                <div className="grid grid-cols-1 sm:grid-cols-4 gap-3">
                  <div>
                    <label className="block text-text-muted mb-1">SSH Host / IP Ubuntu</label>
                    <input
                      type="text"
                      required
                      value={syncSshHost}
                      onChange={(e) => setSyncSshHost(e.target.value)}
                      placeholder="10.10.1.50"
                      className="w-full bg-bg-panel border border-border-main rounded-lg px-2.5 py-1.5 text-xs"
                    />
                  </div>
                  <div>
                    <label className="block text-text-muted mb-1">SSH Port</label>
                    <input
                      type="number"
                      value={syncSshPort}
                      onChange={(e) => setSyncSshPort(e.target.value)}
                      className="w-full bg-bg-panel border border-border-main rounded-lg px-2.5 py-1.5 text-xs"
                    />
                  </div>
                  <div>
                    <label className="block text-text-muted mb-1">SSH Username</label>
                    <input
                      type="text"
                      required
                      value={syncSshUser}
                      onChange={(e) => setSyncSshUser(e.target.value)}
                      placeholder="ubuntu"
                      className="w-full bg-bg-panel border border-border-main rounded-lg px-2.5 py-1.5 text-xs"
                    />
                  </div>
                  <div>
                    <label className="block text-text-muted mb-1">SSH Password (Opsional jika pakai Key)</label>
                    <input
                      type="password"
                      value={syncSshPass}
                      onChange={(e) => setSyncSshPass(e.target.value)}
                      placeholder={editingSyncId ? 'Kosongkan jika tidak ubah' : 'Password SSH'}
                      className="w-full bg-bg-panel border border-border-main rounded-lg px-2.5 py-1.5 text-xs"
                    />
                  </div>
                </div>

                <div className="grid grid-cols-1 sm:grid-cols-3 gap-3">
                  <div className="sm:col-span-2">
                    <label className="block text-text-muted mb-1">Path Folder Sumber di Server Ubuntu</label>
                    <input
                      type="text"
                      required
                      value={syncSourcePath}
                      onChange={(e) => setSyncSourcePath(e.target.value)}
                      placeholder="/var/www/html/uploads"
                      className="w-full bg-bg-panel border border-border-main rounded-lg px-2.5 py-1.5 text-xs font-mono"
                    />
                  </div>
                  <div>
                    <div className="flex items-center justify-between mb-1">
                      <label className="block text-text-muted">Private Key PEM (Opsional)</label>
                      <button
                        type="button"
                        onClick={() => syncKeyFileInputRef.current?.click()}
                        className="inline-flex items-center gap-1 px-2 py-0.5 rounded border border-border-main bg-bg-panel hover:border-blue-500 text-[10px] font-semibold text-blue-500"
                      >
                        <Upload className="w-3 h-3" />
                        <span>Upload .pem</span>
                      </button>
                      <input
                        ref={syncKeyFileInputRef}
                        type="file"
                        accept=".pem,.key,.txt,*"
                        className="hidden"
                        onChange={async (e) => {
                          const f = e.target.files?.[0];
                          if (f) {
                            const txt = await f.text();
                            setSyncSshKey(txt);
                            addToast({ type: 'success', title: `Key "${f.name}" dimuat` });
                          }
                          e.target.value = '';
                        }}
                      />
                    </div>
                    <textarea
                      rows={2}
                      value={syncSshKey}
                      onChange={(e) => setSyncSshKey(e.target.value)}
                      placeholder="-----BEGIN RSA PRIVATE KEY-----"
                      className="w-full bg-bg-panel border border-border-main rounded-lg px-2.5 py-1.5 text-[11px] font-mono"
                    />
                  </div>
                </div>

                <div className="grid grid-cols-1 sm:grid-cols-4 gap-3 items-end">
                  <div>
                    <label className="block text-text-muted mb-1">Filter Ekstensi</label>
                    <input
                      type="text"
                      value={syncAllowedExt}
                      onChange={(e) => setSyncAllowedExt(e.target.value)}
                      placeholder="Kosong = Gambar+PDF/Office, * = Semua"
                      className="w-full bg-bg-panel border border-border-main rounded-lg px-2.5 py-1.5 text-xs"
                    />
                  </div>
                  <div>
                    <label className="block text-text-muted mb-1">Worker Paralel (1-20)</label>
                    <input
                      type="number"
                      min={1}
                      max={20}
                      value={syncConcurrency}
                      onChange={(e) => setSyncConcurrency(e.target.value)}
                      className="w-full bg-bg-panel border border-border-main rounded-lg px-2.5 py-1.5 text-xs"
                    />
                  </div>
                  <div>
                    <label className="block text-text-muted mb-1">Cron Schedule WIB (Opsional)</label>
                    <input
                      type="text"
                      value={syncCron}
                      onChange={(e) => setSyncCron(e.target.value)}
                      placeholder="0 */15 * * * * atau 0 0 23 * * *"
                      className="w-full bg-bg-panel border border-border-main rounded-lg px-2.5 py-1.5 text-xs font-mono"
                    />
                  </div>
                  <div className="flex items-center gap-4 pb-1.5">
                    <label className="flex items-center gap-1.5 cursor-pointer">
                      <input
                        type="checkbox"
                        checked={syncIsActive}
                        onChange={(e) => setSyncIsActive(e.target.checked)}
                      />
                      <span>Aktifkan Schedule</span>
                    </label>
                    <label className="flex items-center gap-1.5 cursor-pointer">
                      <input
                        type="checkbox"
                        checked={syncOverwrite}
                        onChange={(e) => setSyncOverwrite(e.target.checked)}
                      />
                      <span>Overwrite</span>
                    </label>
                  </div>
                </div>

                <div className="flex items-center justify-end gap-2 pt-1">
                  <button
                    type="button"
                    onClick={handleTestSyncSsh}
                    disabled={testingSyncSsh}
                    className="flex items-center gap-1.5 px-3 py-1.5 rounded-lg border border-border-main bg-bg-panel hover:border-blue-500 text-xs font-semibold"
                  >
                    {testingSyncSsh ? <Loader2 className="w-3.5 h-3.5 animate-spin" /> : <PlugZap className="w-3.5 h-3.5 text-blue-500" />}
                    <span>Test Koneksi SSH &amp; Hitung File</span>
                  </button>
                  <button
                    type="submit"
                    disabled={savingSyncJob}
                    className="flex items-center gap-1.5 px-4 py-1.5 rounded-lg bg-blue-600 hover:bg-blue-700 text-white text-xs font-semibold disabled:opacity-50"
                  >
                    {savingSyncJob ? <Loader2 className="w-3.5 h-3.5 animate-spin" /> : <Check className="w-3.5 h-3.5" />}
                    <span>{editingSyncId ? 'Simpan Perubahan' : 'Simpan Sync Job'}</span>
                  </button>
                </div>
              </form>

              {/* Sync Jobs List */}
              <div className="space-y-2.5">
                <h4 className="text-xs font-bold uppercase tracking-wider text-text-muted">
                  Daftar Folder Sync Jobs ({syncJobs.length})
                </h4>
                {syncJobs.length === 0 ? (
                  <p className="text-xs text-text-muted py-4 text-center border border-dashed border-border-main rounded-xl">
                    Belum ada job sync folder server. Buat job baru di form atas.
                  </p>
                ) : (
                  syncJobs.map((job) => {
                    const done = job.uploadedCount + job.skippedCount;
                    const pct = job.totalFiles > 0 ? Math.min(100, Math.round((done / job.totalFiles) * 100)) : 0;
                    const isRunning = job.status === 'RUNNING' || job.status === 'SCANNING';
                    return (
                      <div
                        key={job.id}
                        className="bg-bg-editor/40 border border-border-main rounded-xl p-3.5 space-y-2 text-xs"
                      >
                        <div className="flex flex-wrap items-center justify-between gap-2">
                          <div className="min-w-0">
                            <div className="flex items-center gap-2">
                              <span className="font-bold text-text-main">{job.name}</span>
                              <span
                                className={clsx(
                                  'px-2 py-0.5 rounded-full text-[10px] font-bold',
                                  isRunning
                                    ? 'bg-blue-500/15 text-blue-500'
                                    : job.status === 'COMPLETED'
                                    ? 'bg-emerald-500/15 text-emerald-500'
                                    : job.status === 'FAILED'
                                    ? 'bg-red-500/15 text-red-500'
                                    : 'bg-amber-500/15 text-amber-500'
                                )}
                              >
                                {job.status}
                              </span>
                              {job.isActive && job.cronExpression && (
                                <span className="inline-flex items-center gap-1 px-2 py-0.5 rounded bg-bg-panel border border-border-main text-[10px] font-mono text-text-muted">
                                  <Clock className="w-3 h-3" />
                                  {job.cronExpression}
                                </span>
                              )}
                            </div>
                            <p className="text-[11px] text-text-muted mt-0.5 font-mono truncate">
                              {job.sshUsername}@{job.sshHost}:{job.sshPort} {job.sourcePath} → s3://{job.bucket}/{job.basePrefix}
                            </p>
                          </div>

                          <div className="flex items-center gap-1.5 shrink-0">
                            {isRunning ? (
                              <button
                                type="button"
                                onClick={() => handlePauseSyncJob(job)}
                                className="flex items-center gap-1 px-2.5 py-1 rounded-lg bg-amber-500 hover:bg-amber-600 text-white font-semibold"
                              >
                                <Pause className="w-3 h-3" />
                                <span>Pause</span>
                              </button>
                            ) : (
                              <button
                                type="button"
                                onClick={() => handleRunSyncJob(job, false)}
                                className="flex items-center gap-1 px-2.5 py-1 rounded-lg bg-emerald-600 hover:bg-emerald-700 text-white font-semibold"
                              >
                                <Play className="w-3 h-3" />
                                <span>{job.status === 'PAUSED' ? 'Lanjutkan' : 'Run Now'}</span>
                              </button>
                            )}
                            {job.failedCount > 0 && !isRunning && (
                              <button
                                type="button"
                                onClick={() => handleRunSyncJob(job, true)}
                                className="flex items-center gap-1 px-2.5 py-1 rounded-lg bg-orange-600 hover:bg-orange-700 text-white font-semibold"
                              >
                                <RotateCw className="w-3 h-3" />
                                <span>Retry Gagal ({job.failedCount})</span>
                              </button>
                            )}
                            <button
                              type="button"
                              onClick={() => handleViewSyncLogs(job)}
                              className="px-2.5 py-1 rounded-lg border border-border-main bg-bg-panel hover:border-blue-500"
                            >
                              Logs
                            </button>
                            <button
                              type="button"
                              onClick={() => {
                                setEditingSyncId(job.id);
                                setSyncName(job.name);
                                setSyncProfileId(job.profileId);
                                setSyncBucket(job.bucket);
                                setSyncBasePrefix(job.basePrefix);
                                setSyncSshHost(job.sshHost);
                                setSyncSshPort(String(job.sshPort));
                                setSyncSshUser(job.sshUsername);
                                setSyncSshPass(job.hasPassword ? '********' : '');
                                setSyncSshKey(job.hasKeyFile ? '********' : '');
                                setSyncSourcePath(job.sourcePath);
                                setSyncAllowedExt(job.allowedExtensions);
                                setSyncConcurrency(String(job.concurrency));
                                setSyncOverwrite(job.overwrite);
                                setSyncCron(job.cronExpression);
                                setSyncIsActive(job.isActive);
                              }}
                              className="p-1.5 rounded-lg border border-border-main bg-bg-panel hover:border-blue-500"
                              title="Edit"
                            >
                              <Pencil className="w-3 h-3" />
                            </button>
                            <button
                              type="button"
                              onClick={() => handleDeleteSyncJob(job)}
                              className="p-1.5 rounded-lg border border-border-main bg-bg-panel hover:border-red-500 text-red-500"
                              title="Hapus"
                            >
                              <Trash2 className="w-3 h-3" />
                            </button>
                          </div>
                        </div>

                        {/* Progress Bar */}
                        <div className="space-y-1">
                          <div className="w-full h-2 rounded-full bg-bg-panel overflow-hidden border border-border-main/60">
                            <div
                              className="h-full bg-blue-600 transition-all duration-300"
                              style={{ width: `${pct}%` }}
                            />
                          </div>
                          <div className="flex flex-wrap items-center justify-between text-[11px] text-text-muted">
                            <span>
                              Progress: <b>{pct}%</b> ({done.toLocaleString()} / {job.totalFiles.toLocaleString()}) • Upload:{' '}
                              <b className="text-emerald-500">{job.uploadedCount.toLocaleString()}</b> • Skip:{' '}
                              <b>{job.skippedCount.toLocaleString()}</b> • Gagal:{' '}
                              <b className={job.failedCount > 0 ? 'text-red-500' : ''}>{job.failedCount.toLocaleString()}</b>
                            </span>
                            {job.lastMessage && <span className="truncate max-w-md">{job.lastMessage}</span>}
                          </div>
                        </div>
                      </div>
                    );
                  })
                )}
              </div>

              {syncLogsJobName && (
                <div className="fixed inset-0 z-[70] flex items-center justify-center bg-black/60 p-4" onClick={() => setSyncLogsJobName(null)}>
                  <div
                    className="bg-bg-panel border border-border-main rounded-2xl shadow-2xl w-full max-w-3xl max-h-[82vh] flex flex-col overflow-hidden"
                    onClick={(e) => e.stopPropagation()}
                  >
                    <div className="flex items-center justify-between px-4 py-3 border-b border-border-main">
                      <div>
                        <h4 className="font-bold text-sm text-text-main">Log Checkpoint: {syncLogsJobName}</h4>
                        <p className="text-[11px] text-text-muted">Menampilkan hingga 100 file terbaru (FAILED diprioritaskan di atas).</p>
                      </div>
                      <button
                        type="button"
                        onClick={() => setSyncLogsJobName(null)}
                        className="px-2.5 py-1 rounded-lg border border-border-main text-xs text-text-muted hover:text-text-main hover:bg-bg-hover cursor-pointer"
                      >
                        Tutup
                      </button>
                    </div>
                    <div className="flex flex-wrap items-center gap-2 px-4 py-2.5 border-b border-border-main bg-bg-editor/40 text-xs">
                      <div className="flex items-center gap-1">
                        {(['ALL', 'UPLOADED', 'SKIPPED', 'FAILED'] as const).map((st) => (
                          <button
                            key={st}
                            type="button"
                            onClick={() => setSyncLogsFilter(st)}
                            className={clsx(
                              'px-2.5 py-1 rounded-lg font-semibold cursor-pointer border text-[11px]',
                              syncLogsFilter === st
                                ? 'bg-blue-600 text-white border-blue-600'
                                : 'bg-bg-panel text-text-muted border-border-main hover:text-text-main'
                            )}
                          >
                            {st === 'ALL' ? `Semua (${syncLogs.length})` : `${st} (${syncLogs.filter((l) => l.status === st).length})`}
                          </button>
                        ))}
                      </div>
                      <input
                        type="text"
                        value={syncLogsSearch}
                        onChange={(e) => setSyncLogsSearch(e.target.value)}
                        placeholder="Cari nama file..."
                        className="flex-1 min-w-[160px] bg-bg-panel border border-border-main rounded-lg px-2.5 py-1 text-xs outline-none focus:border-blue-500"
                      />
                    </div>
                    <div className="flex-1 overflow-y-auto p-4 space-y-1.5 font-mono text-[11px]">
                      {(() => {
                        const filtered = syncLogs.filter((l) => {
                          if (syncLogsFilter !== 'ALL' && l.status !== syncLogsFilter) return false;
                          if (syncLogsSearch.trim() && !l.relPath.toLowerCase().includes(syncLogsSearch.trim().toLowerCase())) return false;
                          return true;
                        });
                        if (filtered.length === 0) {
                          return <p className="text-text-muted text-center py-8 font-sans">Tidak ada log yang cocok dengan filter.</p>;
                        }
                        return filtered.map((l, i) => (
                          <div key={`${l.relPath}-${i}`} className="flex items-start justify-between gap-3 border-b border-border-main/40 pb-1.5">
                            <div className="min-w-0">
                              <div className="truncate text-text-main">{l.relPath}</div>
                              {l.updatedAt && <div className="text-[10px] text-text-muted">{new Date(l.updatedAt).toLocaleString('id-ID')}</div>}
                            </div>
                            <span
                              className={clsx(
                                'shrink-0 px-2 py-0.5 rounded font-bold text-[10px]',
                                l.status === 'FAILED'
                                  ? 'bg-red-500/15 text-red-500'
                                  : l.status === 'SKIPPED'
                                  ? 'bg-amber-500/15 text-amber-500'
                                  : 'bg-emerald-500/15 text-emerald-500'
                              )}
                            >
                              {l.status}
                              {l.errorMessage ? `: ${l.errorMessage}` : ''}
                            </span>
                          </div>
                        ));
                      })()}
                    </div>
                  </div>
                </div>
              )}
            </div>
          </div>
        </div>
      )}
    </div>
  );
};
