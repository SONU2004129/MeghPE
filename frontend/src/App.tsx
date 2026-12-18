import React, { useState, useRef, useCallback, useEffect } from "react";
import { motion, AnimatePresence } from "motion/react";
import {
  Image as ImageIcon,
  Scissors,
  Sparkles,
  UserCircle,
  PaintBucket,
  PenTool,
  Layers,
  Spline,
  Sun,
  Moon,
  Upload,
  Download,
  RefreshCw,
  Loader2,
  GripVertical,
  X,
  FileText,
  AlignLeft,
} from "lucide-react";
import "./fonts.css";

// ─── Types ───────────────────────────────────────────────────────────────────

type ToolId = "remove-bg" | "enhance" | "restore" | "colorize" | "vectorize" | "export-psd" | "export-ai" | "pdf-to-word" | "pdf-to-text";

interface ToolConfig {
  id: ToolId;
  label: string;
  Icon: React.FC<{ size?: number }>;
  gradient: string;
  glowColor: string;
  cssFilter: string;
}

// ─── Tool definitions ─────────────────────────────────────────────────────────

const TOOLS: ToolConfig[] = [
  {
    id: "remove-bg",
    label: "Remove Background",
    Icon: Scissors,
    gradient: "linear-gradient(135deg, #8b5cf6, #a855f7, #ec4899)",
    glowColor: "139, 92, 246",
    cssFilter: "contrast(1.1) saturate(0.7) brightness(1.05)",
  },
  {
    id: "enhance",
    label: "Enhance & Upscale",
    Icon: Sparkles,
    gradient: "linear-gradient(135deg, #6366f1, #3b82f6, #06b6d4)",
    glowColor: "99, 102, 241",
    cssFilter: "contrast(1.2) brightness(1.12) saturate(1.35)",
  },
  {
    id: "restore",
    label: "Restore Faces",
    Icon: UserCircle,
    gradient: "linear-gradient(135deg, #f43f5e, #ec4899, #f97316)",
    glowColor: "244, 63, 94",
    cssFilter: "brightness(1.08) contrast(1.1) saturate(1.1)",
  },
  {
    id: "colorize",
    label: "Colorize Photo",
    Icon: PaintBucket,
    gradient: "linear-gradient(135deg, #10b981, #14b8a6, #06b6d4)",
    glowColor: "16, 185, 129",
    cssFilter: "sepia(0.25) saturate(2) hue-rotate(25deg)",
  },
  {
    id: "vectorize",
    label: "Convert to SVG",
    Icon: PenTool,
    gradient: "linear-gradient(135deg, #f59e0b, #f97316, #ef4444)",
    glowColor: "245, 158, 11",
    cssFilter: "grayscale(0.6) contrast(1.5) brightness(1.05)",
  },
  {
    id: "export-psd",
    label: "Export PSD (Layered)",
    Icon: Layers,
    gradient: "linear-gradient(135deg, #2563eb, #0ea5e9, #22d3ee)",
    glowColor: "14, 165, 233",
    cssFilter: "none",
  },
  {
    id: "export-ai",
    label: "Export AI (Vector)",
    Icon: Spline,
    gradient: "linear-gradient(135deg, #fbbf24, #f97316, #ea580c)",
    glowColor: "249, 115, 22",
    cssFilter: "none",
  },
  {
    id: "pdf-to-word",
    label: "PDF to Word",
    Icon: FileText,
    gradient: "linear-gradient(135deg, #2563eb, #3b82f6, #60a5fa)",
    glowColor: "59, 130, 246",
    cssFilter: "none",
  },
  {
    id: "pdf-to-text",
    label: "PDF to Text",
    Icon: AlignLeft,
    gradient: "linear-gradient(135deg, #4b5563, #6b7280, #9ca3af)",
    glowColor: "107, 114, 128",
    cssFilter: "none",
  },
];

// ─── DiamondCard ──────────────────────────────────────────────────────────────

function DiamondCard({
  tool,
  isActive,
  onClick,
  disabled,
}: {
  tool: ToolConfig;
  isActive: boolean;
  onClick: () => void;
  disabled: boolean;
}) {
  const { Icon } = tool;
  const canInteract = !disabled || isActive;

  return (
    <motion.div
      className="flex flex-col items-center gap-3 select-none"
      style={{ cursor: canInteract ? "pointer" : "not-allowed" }}
      onClick={canInteract ? onClick : undefined}
      whileHover={canInteract ? { y: -6 } : {}}
      transition={{ type: "spring", stiffness: 500, damping: 30 }}
    >
      <div
        className="relative flex items-center justify-center"
        style={{ width: 80, height: 80 }}
      >
        {/* Diamond */}
        <div
          className="absolute transition-all duration-500"
          style={{
            width: 56,
            height: 56,
            transform: "rotate(45deg)",
            background: isActive ? tool.gradient : "rgba(255,255,255,0.05)",
            border: isActive ? "none" : "1px solid rgba(255,255,255,0.12)",
            boxShadow: isActive
              ? `0 0 24px rgba(${tool.glowColor}, 0.55), 0 0 48px rgba(${tool.glowColor}, 0.25)`
              : "none",
            filter:
              disabled && !isActive ? "grayscale(1) opacity(0.35)" : "none",
          }}
        />
        {/* Icon — sits above the diamond, no rotation needed */}
        <div
          className="absolute inset-0 flex items-center justify-center transition-colors duration-300"
          style={{ color: isActive ? "#fff" : "rgba(255,255,255,0.45)" }}
        >
          <Icon size={20} />
        </div>
      </div>

      <div className="flex flex-col items-center gap-1.5">
        <span
          className="text-[10px] font-medium tracking-widest uppercase transition-colors duration-300"
          style={{ color: isActive ? "#fff" : "rgba(255,255,255,0.38)" }}
        >
          {tool.label}
        </span>
        <AnimatePresence>
          {isActive && (
            <motion.div
              key="dot"
              initial={{ scale: 0, opacity: 0 }}
              animate={{ scale: 1, opacity: 1 }}
              exit={{ scale: 0, opacity: 0 }}
              className="rounded-full"
              style={{
                width: 5,
                height: 5,
                background: `rgb(${tool.glowColor})`,
                boxShadow: `0 0 6px rgba(${tool.glowColor}, 0.9)`,
              }}
            />
          )}
        </AnimatePresence>
      </div>
    </motion.div>
  );
}

// ─── AIButton ─────────────────────────────────────────────────────────────────

interface AIButtonProps {
  variant?: "glass" | "ai-gradient";
  children: React.ReactNode;
  onClick?: () => void;
  loading?: boolean;
  disabled?: boolean;
  className?: string;
  icon?: React.ReactNode;
}

function AIButton({
  variant = "glass",
  children,
  onClick,
  loading = false,
  disabled = false,
  className = "",
  icon,
}: AIButtonProps) {
  const base =
    "relative flex items-center gap-2 px-5 py-2.5 rounded-2xl text-sm font-medium transition-all duration-200 select-none overflow-hidden disabled:opacity-50 disabled:cursor-not-allowed";

  if (variant === "ai-gradient") {
    return (
      <motion.button
        className={`${base} text-white ${className}`}
        style={{
          background: "linear-gradient(135deg, #7c3aed, #4f46e5, #0891b2)",
          backgroundSize: "200% 200%",
          animation: loading ? "none" : "gradientShift 3s ease infinite",
          boxShadow: "0 4px 20px rgba(99,102,241,0.4)",
        }}
        whileHover={!disabled ? { scale: 1.02 } : {}}
        whileTap={!disabled ? { scale: 0.97 } : {}}
        onClick={onClick}
        disabled={disabled || loading}
      >
        {loading ? (
          <Loader2 size={14} className="animate-spin" />
        ) : (
          icon
        )}
        {children}
        {/* Floating particles */}
        {!loading && (
          <div className="absolute inset-0 pointer-events-none overflow-hidden">
            {[0, 1, 2, 3].map((i) => (
              <div
                key={i}
                className="absolute rounded-full bg-white"
                style={{
                  width: 3,
                  height: 3,
                  left: `${18 + i * 22}%`,
                  top: `${40 + (i % 2) * 20}%`,
                  opacity: 0.3,
                  animation: `particleFloat ${1.6 + i * 0.4}s ease-in-out infinite alternate`,
                  animationDelay: `${i * 0.25}s`,
                }}
              />
            ))}
          </div>
        )}
      </motion.button>
    );
  }

  return (
    <motion.button
      className={`${base} bg-white/5 border border-white/10 backdrop-blur-sm text-white/70 hover:text-white hover:bg-white/10 hover:border-white/20 ${className}`}
      whileHover={!disabled ? { scale: 1.02 } : {}}
      whileTap={!disabled ? { scale: 0.97 } : {}}
      onClick={onClick}
      disabled={disabled || loading}
    >
      {loading ? <Loader2 size={14} className="animate-spin" /> : icon}
      {children}
    </motion.button>
  );
}

// ─── BeforeAfterSlider ────────────────────────────────────────────────────────

function BeforeAfterSlider({
  original,
  processedImage,
  cssFilter,
}: {
  original: string;
  processedImage?: string | null;
  cssFilter: string;
}) {
  const [pos, setPos] = useState(50);
  const [dragging, setDragging] = useState(false);
  const ref = useRef<HTMLDivElement>(null);

  const updatePos = useCallback((clientX: number) => {
    if (!ref.current) return;
    const rect = ref.current.getBoundingClientRect();
    const pct = Math.max(0, Math.min(100, ((clientX - rect.left) / rect.width) * 100));
    setPos(pct);
  }, []);

  useEffect(() => {
    const onMove = (e: MouseEvent) => {
      if (dragging) updatePos(e.clientX);
    };
    const onUp = () => setDragging(false);
    window.addEventListener("mousemove", onMove);
    window.addEventListener("mouseup", onUp);
    return () => {
      window.removeEventListener("mousemove", onMove);
      window.removeEventListener("mouseup", onUp);
    };
  }, [dragging, updatePos]);

  return (
    <div
      ref={ref}
      className="relative w-full h-full overflow-hidden select-none"
      style={{ borderRadius: 16, cursor: "col-resize" }}
    >
      {/* Before */}
      <img
        src={original}
        alt="Original"
        className="absolute inset-0 w-full h-full object-contain bg-black/30"
        draggable={false}
      />
      {/* After — clipped */}
      <div
        className="absolute inset-0 overflow-hidden"
        style={{ clipPath: `inset(0 ${100 - pos}% 0 0)` }}
      >
        <img
          src={processedImage || original}
          alt="Processed"
          className="absolute inset-0 w-full h-full object-contain bg-black/30"
          style={{ filter: cssFilter }}
          draggable={false}
        />
      </div>

      {/* Divider line */}
      <div
        className="absolute top-0 bottom-0 w-px"
        style={{
          left: `${pos}%`,
          transform: "translateX(-50%)",
          background: "rgba(255,255,255,0.85)",
          boxShadow: "0 0 8px rgba(255,255,255,0.5)",
          cursor: "col-resize",
        }}
        onMouseDown={(e) => {
          e.preventDefault();
          setDragging(true);
        }}
      >
        {/* Handle */}
        <div
          className="absolute top-1/2 left-1/2 -translate-x-1/2 -translate-y-1/2 flex items-center justify-center rounded-full bg-white shadow-xl"
          style={{ width: 32, height: 32 }}
        >
          <GripVertical size={13} className="text-gray-600" />
        </div>
      </div>

      {/* Labels */}
      <span className="absolute top-3 left-3 text-[10px] font-semibold tracking-widest uppercase text-white/70 px-2 py-1 rounded-md bg-black/40 backdrop-blur-sm">
        Before
      </span>
      <span className="absolute top-3 right-3 text-[10px] font-semibold tracking-widest uppercase text-white/70 px-2 py-1 rounded-md bg-black/40 backdrop-blur-sm">
        After
      </span>
    </div>
  );
}

// ─── ImageUploader ─────────────────────────────────────────────────────────────

function ImageUploader({ onUpload, isPdfMode }: { onUpload: (data: { file: File, url: string }) => void, isPdfMode: boolean }) {
  const [dragOver, setDragOver] = useState(false);
  const fileInputRef = useRef<HTMLInputElement>(null);

  const handleFile = (file: File) => {
    if (!isPdfMode && !file.type.startsWith("image/")) {
      alert("Please upload an image file");
      return;
    }
    if (isPdfMode && file.type !== "application/pdf") {
      alert("Please upload a PDF file");
      return;
    }
    const url = URL.createObjectURL(file);
    onUpload({ file, url });
  };

  return (
    <motion.div
      className="relative w-full h-full flex flex-col items-center justify-center"
      style={{
        borderRadius: 20,
        border: dragOver
          ? "2px dashed rgba(99,102,241,0.8)"
          : "2px dashed rgba(255,255,255,0.1)",
        background: dragOver
          ? "rgba(99,102,241,0.06)"
          : "rgba(255,255,255,0.02)",
        backdropFilter: "blur(12px)",
        boxShadow: dragOver ? "inset 0 0 40px rgba(99,102,241,0.08)" : "none",
        transition: "all 0.25s ease",
      }}
      onDragOver={(e) => {
        e.preventDefault();
        setDragOver(true);
      }}
      onDragLeave={() => setDragOver(false)}
      onDrop={(e) => {
        e.preventDefault();
        setDragOver(false);
        const file = e.dataTransfer.files[0];
        if (file) handleFile(file);
      }}
    >
      <div className="absolute inset-0 bg-[url('https://www.transparenttextures.com/patterns/cubes.png')] opacity-[0.03] mix-blend-overlay"></div>
      
      <input
        ref={fileInputRef}
        type="file"
        accept={isPdfMode ? "application/pdf" : "image/*"}
        className="hidden"
        onChange={(e) => {
          const file = e.target.files?.[0];
          if (file) handleFile(file);
        }}
      />

      <motion.div
        animate={{ y: dragOver ? -10 : 0 }}
        transition={{ type: "spring", stiffness: 400, damping: 25 }}
        className="flex flex-col items-center gap-5 px-8 text-center"
      >
        <motion.div
          animate={{ y: [0, -10, 0] }}
          transition={{ repeat: Infinity, duration: 2, ease: "easeInOut" }}
          className="p-6 rounded-full bg-indigo-500/10 mb-6"
        >
          {isPdfMode ? <FileText size={48} className="text-indigo-400" /> : <Upload size={48} className="text-indigo-400" />}
        </motion.div>
        
        <h3 className="text-2xl font-bold text-white mb-2 tracking-tight">
          {isPdfMode ? "Upload your PDF" : "Drop your image here"}
        </h3>
        <p className="text-indigo-200/60 mb-8 max-w-sm text-center">
          {isPdfMode ? "Supports standard PDF files." : "Supports JPG, PNG, WebP up to 10MB. We'll handle the rest."}
        </p>

        <AIButton
          variant="glass"
          icon={isPdfMode ? <FileText size={13} /> : <Upload size={13} />}
          onClick={() => fileInputRef.current?.click()}
        >
          {isPdfMode ? "Choose PDF" : "Choose Image"}
        </AIButton>
      </motion.div>
    </motion.div>
  );
}

// ─── Main App ─────────────────────────────────────────────────────────────────

export default function App() {
  const [isDark, setIsDark] = useState(true);
  const [activeTool, setActiveTool] = useState<ToolId>("enhance");
  const [uploadedFile, setUploadedFile] = useState<File | null>(null);
  const [uploaded, setUploaded] = useState<string | null>(null);
  const [processed, setProcessed] = useState<string | null>(null);
  const [processing, setProcessing] = useState(false);
  const [fileName, setFileName] = useState("enhanced-image");
  const [error, setError] = useState<string | null>(null);

  const tool = TOOLS.find((t) => t.id === activeTool)!;
  const isPdfMode = activeTool === "pdf-to-word" || activeTool === "pdf-to-text";

  const isExport = activeTool === "export-psd" || activeTool === "export-ai";
  const extension = ({
    "export-psd": ".psd",
    "export-ai": ".ai",
    "pdf-to-word": ".docx",
    "pdf-to-text": ".txt",
    vectorize: ".svg",
  } as Partial<Record<ToolId, string>>)[activeTool] ?? ".png";

  useEffect(() => () => {
    if (processed) URL.revokeObjectURL(processed);
  }, [processed]);

  const handleProcess = async () => {
    if (!uploadedFile || processing) return;
    setProcessing(true);
    setError(null);
    
    const formData = new FormData();
    formData.append("file", uploadedFile);

    const route: Partial<Record<ToolId, string>> = { "remove-bg": "remove-background", restore: "restore-face", colorize: "colorise" };
    const endpoint = `/process/${route[activeTool] ?? activeTool}`;

    try {
      const response = await fetch(`http://localhost:8000/api/v1${endpoint}`, {
        method: "POST",
        body: formData,
      });

      if (!response.ok) {
        throw new Error("Failed to process.");
      }

      const blob = await response.blob();
      setProcessed(URL.createObjectURL(blob));
      
      const originalName = uploadedFile.name.replace(/\.[^.]+$/, "");
      if (activeTool === "pdf-to-word") {
        setFileName(`${originalName}-converted`);
      } else if (activeTool === "pdf-to-text") {
        setFileName(`${originalName}-extracted`);
      } else if (activeTool === "export-psd") {
        setFileName(`${originalName}-layered`);
      } else if (activeTool === "vectorize" || activeTool === "export-ai") {
        setFileName(`${originalName}-vectorized`);
      } else {
        setFileName(`${originalName}-processed`);
      }
    } catch (err: any) {
      setError(err.message || "An error occurred");
    } finally {
      setProcessing(false);
    }
  };

  const handleReset = () => {
    setUploadedFile(null);
    setUploaded(null);
    setProcessed(null);
    setProcessing(false);
    setError(null);
  };

  const handleDownload = () => {
    if (!processed) return;
    const a = document.createElement("a");
    a.href = processed;
    
    a.download = `${fileName || "result"}${extension}`;
    document.body.appendChild(a);
    a.click();
    document.body.removeChild(a);
  };

  return (
    <>
      <style>{`
        @keyframes gradientShift {
          0%, 100% { background-position: 0% 50%; }
          50%       { background-position: 100% 50%; }
        }
        @keyframes particleFloat {
          from { transform: translateY(0)   scale(1);   opacity: 0.35; }
          to   { transform: translateY(-7px) scale(1.3); opacity: 0; }
        }
        @keyframes ambientPulse {
          0%, 100% { opacity: 0.18; transform: scale(1); }
          50%      { opacity: 0.28; transform: scale(1.08); }
        }
        * { font-family: 'Figtree', system-ui, sans-serif; }
        ::-webkit-scrollbar { display: none; }
      `}</style>

      <div className={isDark ? "dark" : ""} style={{ minHeight: "100vh" }}>
        <div
          className="relative min-h-screen bg-background text-foreground overflow-hidden"
          style={{ fontFamily: "'Figtree', system-ui, sans-serif" }}
        >
          {/* Ambient glow blobs */}
          <div className="fixed inset-0 pointer-events-none overflow-hidden">
            <div
              className="absolute rounded-full blur-3xl"
              style={{
                width: 480,
                height: 480,
                top: -120,
                left: -100,
                background: "radial-gradient(circle, rgba(124,58,237,0.22), transparent 70%)",
                animation: "ambientPulse 8s ease-in-out infinite",
              }}
            />
            <div
              className="absolute rounded-full blur-3xl"
              style={{
                width: 400,
                height: 400,
                bottom: -100,
                right: -80,
                background: "radial-gradient(circle, rgba(6,182,212,0.18), transparent 70%)",
                animation: "ambientPulse 10s ease-in-out infinite reverse",
              }}
            />
            <div
              className="absolute rounded-full blur-3xl"
              style={{
                width: 300,
                height: 300,
                top: "50%",
                left: "50%",
                transform: "translate(-50%,-50%)",
                background: "radial-gradient(circle, rgba(79,70,229,0.08), transparent 70%)",
              }}
            />
          </div>

          {/* ── Header ── */}
          <header
            className="relative z-20 flex items-center justify-between px-8 py-4"
            style={{ borderBottom: "1px solid rgba(255,255,255,0.07)" }}
          >
            <div className="flex items-center gap-3">
              <div
                className="flex items-center justify-center rounded-xl"
                style={{
                  width: 34,
                  height: 34,
                  background: "linear-gradient(135deg, #7c3aed, #06b6d4)",
                }}
              >
                <ImageIcon size={16} className="text-white" />
              </div>
              <span className="text-white text-[17px] font-semibold tracking-tight">
                MeghPE
              </span>
              <span
                className="text-[10px] font-medium tracking-widest uppercase text-white/40 px-2 py-0.5 rounded-full"
                style={{ border: "1px solid rgba(255,255,255,0.1)" }}
              >
                Beta
              </span>
            </div>

            <motion.button
              className="flex items-center justify-center rounded-xl text-white/50 hover:text-white transition-colors"
              style={{
                width: 36,
                height: 36,
                background: "rgba(255,255,255,0.05)",
                border: "1px solid rgba(255,255,255,0.1)",
              }}
              whileHover={{ scale: 1.05 }}
              whileTap={{ scale: 0.95 }}
              onClick={() => setIsDark(!isDark)}
              aria-label="Toggle theme"
            >
              {isDark ? <Sun size={15} /> : <Moon size={15} />}
            </motion.button>
          </header>

          {/* ── Main ── */}
          <main className="relative z-10 max-w-4xl mx-auto px-6 py-10 space-y-10">
            {/* Tool nav */}
            <section>
              <p
                className="text-center text-[10px] font-semibold tracking-widest uppercase mb-7"
                style={{ color: "rgba(255,255,255,0.28)" }}
              >
                AI Tools
              </p>
              <div className="flex items-start justify-center gap-6 flex-wrap">
                {TOOLS.map((t) => (
                  <DiamondCard
                    key={t.id}
                    tool={t}
                    isActive={activeTool === t.id}
                    onClick={() => {
                      const nextIsPdf = t.id === "pdf-to-word" || t.id === "pdf-to-text";
                      if (nextIsPdf !== isPdfMode) handleReset();
                      setError(null);
                      setActiveTool(t.id);
                      if (processed) setProcessed(null);
                    }}
                    disabled={processing}
                  />
                ))}
              </div>
            </section>

            {/* Active tool badge */}
            <AnimatePresence mode="wait">
              <motion.div
                key={activeTool}
                initial={{ opacity: 0, y: -6 }}
                animate={{ opacity: 1, y: 0 }}
                exit={{ opacity: 0, y: 6 }}
                transition={{ duration: 0.2 }}
                className="flex items-center justify-center"
              >
                <div
                  className="flex items-center gap-2 px-4 py-1.5 rounded-full text-xs font-medium text-white/80"
                  style={{
                    background: `rgba(${tool.glowColor}, 0.12)`,
                    border: `1px solid rgba(${tool.glowColor}, 0.3)`,
                  }}
                >
                  <tool.Icon size={12} />
                  {tool.label}
                </div>
              </motion.div>
            </AnimatePresence>

            {/* Workspace */}
            <section>
              <div className="flex-1 w-full max-w-7xl mx-auto flex items-center justify-center relative p-4">
                <AnimatePresence mode="wait">
                  {!uploaded ? (
                    <motion.div
                      key="uploader"
                      className="w-full h-full"
                      initial={{ opacity: 0 }}
                      animate={{ opacity: 1 }}
                      exit={{ opacity: 0 }}
                    >
                      <ImageUploader 
                        isPdfMode={isPdfMode}
                        onUpload={({ file, url }) => {
                          setUploadedFile(file);
                          setUploaded(url);
                          setProcessed(null);
                          setError(null);
                        }} 
                      />
                    </motion.div>
                  ) : processed ? (
                    isPdfMode || isExport ? (
                      <motion.div
                        key="pdf-result"
                        className="w-full max-w-2xl glass-panel rounded-3xl p-12 flex flex-col items-center justify-center border border-white/10 relative overflow-hidden shadow-2xl"
                        initial={{ opacity: 0, scale: 0.98 }}
                        animate={{ opacity: 1, scale: 1 }}
                        exit={{ opacity: 0 }}
                      >
                        <div className="absolute inset-0 bg-gradient-to-br from-indigo-500/5 to-purple-500/5"></div>
                        <div className="flex flex-col items-center z-10">
                          <div className="p-5 rounded-full bg-green-500/10 mb-6 border border-green-500/20">
                            <FileText size={48} className="text-green-400 drop-shadow-[0_0_15px_rgba(74,222,128,0.5)]" />
                          </div>
                          <h3 className="text-2xl font-bold text-white mb-2">Conversion Complete!</h3>
                          <p className="text-gray-400 mb-8 text-center max-w-sm">Your {extension} file is ready for download.</p>
                        </div>
                      </motion.div>
                    ) : (
                      <motion.div
                        key="slider"
                        className="w-full h-full"
                        initial={{ opacity: 0, scale: 0.98 }}
                        animate={{ opacity: 1, scale: 1 }}
                        exit={{ opacity: 0 }}
                        transition={{ duration: 0.35 }}
                      >
                        <BeforeAfterSlider
                          original={uploaded}
                          cssFilter={activeTool === 'vectorize' ? 'none' : tool.cssFilter}
                          processedImage={processed}
                        />
                      </motion.div>
                    )
                  ) : (
                    <motion.div
                      key="preview"
                      className="relative w-full h-full rounded-2xl overflow-hidden flex flex-col items-center justify-center"
                      initial={{ opacity: 0 }}
                      animate={{ opacity: 1 }}
                      exit={{ opacity: 0 }}
                      style={{ background: "rgba(0,0,0,0.25)" }}
                    >
                      {isPdfMode ? (
                        <div className="flex flex-col items-center z-10 text-center p-8">
                          <div className="p-5 rounded-full bg-white/5 mb-6 border border-white/10">
                            <FileText size={48} className="text-white/70" />
                          </div>
                          <h3 className="text-xl font-bold text-white mb-2">{uploadedFile?.name}</h3>
                          <p className="text-gray-400 mb-8">Ready to process. Click the button below.</p>
                        </div>
                      ) : (
                        <img
                          src={uploaded}
                          alt="Uploaded"
                          className="w-full h-full object-contain"
                        />
                      )}
                      
                      <AnimatePresence>
                        {processing && (
                          <motion.div
                            key="overlay"
                            className="absolute inset-0 flex flex-col items-center justify-center gap-4"
                            initial={{ opacity: 0 }}
                            animate={{ opacity: 1 }}
                            exit={{ opacity: 0 }}
                            style={{
                              background: "rgba(9,9,15,0.7)",
                              backdropFilter: "blur(10px)",
                            }}
                          >
                            <div className="relative w-12 h-12">
                              <div
                                className="w-12 h-12 rounded-full animate-spin"
                                style={{
                                  border: "2px solid rgba(255,255,255,0.08)",
                                  borderTopColor: `rgb(${tool.glowColor})`,
                                  boxShadow: `0 0 12px rgba(${tool.glowColor}, 0.5)`,
                                }}
                              />
                            </div>
                            <div className="text-center space-y-1">
                              <p className="text-white/85 text-sm font-medium">
                                Processing with AI…
                              </p>
                              <p className="text-white/40 text-xs">{tool.label}</p>
                            </div>
                          </motion.div>
                        )}
                      </AnimatePresence>
                    </motion.div>
                  )}
                </AnimatePresence>
              </div>
            </section>

            {/* Action bar */}
            <AnimatePresence>
              {uploaded && (
                <motion.section
                  key="actions"
                  className="flex items-center justify-center gap-3 flex-wrap"
                  initial={{ opacity: 0, y: 10 }}
                  animate={{ opacity: 1, y: 0 }}
                  exit={{ opacity: 0, y: 10 }}
                  transition={{ duration: 0.25 }}
                >
                  {!processed ? (
                    <>
                      {error && (
                        <div className="w-full text-center text-red-400 mb-2 font-medium">
                          {error}
                        </div>
                      )}
                      <AIButton
                        variant="ai-gradient"
                        icon={<Sparkles size={14} />}
                        onClick={handleProcess}
                        loading={processing}
                        disabled={processing}
                      >
                        {processing ? "Processing…" : isExport ? tool.label : `Apply ${tool.label}`}
                      </AIButton>
                      <AIButton
                        variant="glass"
                        icon={<X size={14} />}
                        onClick={handleReset}
                        disabled={processing}
                      >
                        Cancel
                      </AIButton>
                    </>
                  ) : (
                    <>
                      <div
                        className="flex items-center gap-2 rounded-2xl px-4 py-2.5"
                        style={{
                          background: "rgba(255,255,255,0.05)",
                          border: "1px solid rgba(255,255,255,0.1)",
                        }}
                      >
                        <span className="text-white/35 text-sm">Save as</span>
                        <input
                          type="text"
                          value={fileName}
                          onChange={(e) => setFileName(e.target.value)}
                          className="bg-transparent text-white/90 text-sm outline-none w-32"
                          placeholder="filename"
                          style={{ fontFamily: "'DM Mono', monospace" }}
                        />
                        <span className="text-white/25 text-sm">
                          {extension}
                        </span>
                      </div>
                      <AIButton
                        variant="ai-gradient"
                        icon={<Download size={14} />}
                        onClick={handleDownload}
                      >
                        Download Result
                      </AIButton>
                      <AIButton
                        variant="glass"
                        icon={<RefreshCw size={14} />}
                        onClick={handleReset}
                      >
                        Process Another
                      </AIButton>
                    </>
                  )}
                </motion.section>
              )}
            </AnimatePresence>
          </main>
        </div>
      </div>
    </>
  );
}
