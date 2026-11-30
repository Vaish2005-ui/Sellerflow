'use client';

import { useState, useEffect } from 'react';
import {
  Sparkles,
  Upload,
  Calendar,
  BarChart3,
  Copy,
  Check,
  Zap,
  Image as ImageIcon,
  Tag,
  Clock,
  Layers,
  Flame,
  ArrowRight,
  RefreshCw,
  Sliders,
  DollarSign,
  ShieldCheck,
  FileText,
  Share2,
  MessageSquare
} from 'lucide-react';
import WhatsAppBotSimulator from './components/WhatsAppBotSimulator';

const API_BASE = (process.env.NEXT_PUBLIC_API_BASE_URL || 'http://127.0.0.1:8000').replace(/\/+$/, '');

const DEFAULT_FESTIVALS = [
  { id: 'diwali', name: 'Diwali & Dhanteras', days_until: 'Upcoming', target_date: 'Upcoming', marketing_angle: 'Illuminate your homes with hand-crafted elegance this Diwali!', color_palette: ['#FFB800', '#FF5C00', '#7E00B4'], hashtags: ['#DiwaliDecor', '#FestiveVibes', '#HandmadeDiwali'] },
  { id: 'navratri', name: 'Navratri & Durga Puja', days_until: 'Upcoming', target_date: 'Upcoming', marketing_angle: 'Celebrate with exclusive handmade artisanal decor!', color_palette: ['#E60067', '#8A00C2', '#FF9900'], hashtags: ['#NavratriSpecial', '#DurgaPujaDecor', '#EthnicVibes'] },
  { id: 'karwa_chauth', name: 'Karwa Chauth', days_until: 'Upcoming', target_date: 'Upcoming', marketing_angle: 'Gift your loved ones timeless festive elegance.', color_palette: ['#C70039', '#FFD700', '#900C3F'], hashtags: ['#KarwaChauthGifts', '#HandcraftedLove', '#FestiveGifting'] },
  { id: 'christmas', name: 'Christmas & Year-End', days_until: 'Upcoming', target_date: 'Upcoming', marketing_angle: 'Wrap up the year with cozy handmade holiday decorations!', color_palette: ['#D62828', '#003049', '#FDF0D5'], hashtags: ['#ChristmasDecor', '#HolidayGifts', '#HandmadeChristmas'] },
  { id: 'new_year', name: 'New Year 2026', days_until: 'Upcoming', target_date: 'Upcoming', marketing_angle: 'Start the New Year with fresh aesthetics and handcrafted charm!', color_palette: ['#D4AF37', '#111111', '#00B4D8'], hashtags: ['#NewYearVibes', '#HomeMakeover', '#HandmadeShowpiece'] },
  { id: 'valentine', name: "Valentine's Week", days_until: 'Upcoming', target_date: 'Upcoming', marketing_angle: 'Thoughtful, handcrafted gifts that speak straight from the heart.', color_palette: ['#FF4D6D', '#FF758F', '#FFB3C1'], hashtags: ['#ValentinesGifts', '#HandmadeLove', '#GiftIdeas'] },
  { id: 'holi', name: 'Holi Festival of Colors', days_until: 'Upcoming', target_date: 'Upcoming', marketing_angle: 'Add a splash of vibrant handcrafted joy to your home this Holi season!', color_palette: ['#FF007F', '#7B2CBF', '#00F5D4'], hashtags: ['#HoliSpecial', '#VibrantDecor', '#SpringCrafts'] },
  { id: 'raksha_bandhan', name: 'Raksha Bandhan', days_until: 'Upcoming', target_date: 'Upcoming', marketing_angle: 'Celebrate sibling bonds with unique handmade gifts.', color_palette: ['#FF5722', '#E91E63', '#FFC107'], hashtags: ['#RakhiGifts', '#RakshaBandhan', '#HandmadeHampers'] },
];

export default function Home() {
  const [activeTab, setActiveTab] = useState('studio');

  // Input states
  const [selectedFile, setSelectedFile] = useState(null);
  const [filePreview, setFilePreview] = useState(null);
  const [itemDescription, setItemDescription] = useState('');
  const [selectedStyle, setSelectedStyle] = useState('festive');
  const [selectedFestivalId, setSelectedFestivalId] = useState('diwali');

  // Festival & Analytics state
  const [festivals, setFestivals] = useState(DEFAULT_FESTIVALS);
  const [nearestFestival, setNearestFestival] = useState(null);
  const [analytics, setAnalytics] = useState(null);
  const [history, setHistory] = useState([]);

  // Execution states
  const [isProcessing, setIsProcessing] = useState(false);
  const [processingStep, setProcessingStep] = useState('');
  const [result, setResult] = useState(null);
  const [activeCaptionTab, setActiveCaptionTab] = useState('instagram');
  const [copiedState, setCopiedState] = useState(false);
  const [errorMessage, setErrorMessage] = useState('');

  // Fetch initial data
  useEffect(() => {
    fetchFestivals();
    fetchAnalytics();
    fetchHistory();
  }, []);

  const fetchFestivals = async () => {
    try {
      const res = await fetch(`${API_BASE}/festivals`);
      if (res.ok) {
        const data = await res.json();
        if (data.upcoming_festivals && data.upcoming_festivals.length > 0) {
          setFestivals(data.upcoming_festivals);
        }
        if (data.nearest_festival) {
          setNearestFestival(data.nearest_festival);
          setSelectedFestivalId(data.nearest_festival.id);
        }
      }
    } catch (err) {
      console.log('Could not connect to backend server on port 8000');
    }
  };

  const fetchAnalytics = async () => {
    try {
      const res = await fetch(`${API_BASE}/analytics/costs`);
      if (res.ok) {
        const data = await res.json();
        setAnalytics(data);
      }
    } catch (err) {}
  };

  const fetchHistory = async () => {
    try {
      const res = await fetch(`${API_BASE}/history`);
      if (res.ok) {
        const data = await res.json();
        setHistory(data);
      }
    } catch (err) {}
  };

  const handleFileChange = (e) => {
    const file = e.target.files[0];
    if (file) {
      setSelectedFile(file);
      const reader = new FileReader();
      reader.onloadend = () => {
        setFilePreview(reader.result);
      };
      reader.readAsDataURL(file);
    }
  };

  const clearFile = () => {
    setSelectedFile(null);
    setFilePreview(null);
  };

  const runPipeline = async () => {
    setIsProcessing(true);
    setErrorMessage('');
    setResult(null);

    setProcessingStep('1/4 Analyzing & Classifying product with CLIP AI...');

    const formData = new FormData();
    if (selectedFile) {
      formData.append('file', selectedFile);
    }
    if (itemDescription) {
      formData.append('description', itemDescription);
    }
    formData.append('style', selectedStyle);
    if (selectedFestivalId) {
      formData.append('festival_id', selectedFestivalId);
    }

    try {
      setTimeout(() => setProcessingStep('2/4 Matching upcoming festival theme & lighting...'), 600);
      setTimeout(() => setProcessingStep('3/4 Synthesizing professional visual with FLUX.1-schnell...'), 1200);
      setTimeout(() => setProcessingStep('4/4 Generating multi-platform captions & logging cost analytics...'), 2400);

      const res = await fetch(`${API_BASE}/pipeline`, {
        method: 'POST',
        body: formData,
      });

      if (!res.ok) {
        const errJson = await res.json();
        throw new Error(errJson.detail || 'Failed to process pipeline');
      }

      const data = await res.json();
      setResult(data);
      fetchAnalytics();
      fetchHistory();
    } catch (err) {
      setErrorMessage(err.message || 'Error executing pipeline. Please check backend connection.');
    } finally {
      setIsProcessing(false);
    }
  };

  const copyToClipboard = (text) => {
    navigator.clipboard.writeText(text);
    setCopiedState(true);
    setTimeout(() => setCopiedState(false), 2000);
  };

  const launchFestivalCampaign = (festival) => {
    setSelectedFestivalId(festival.id);
    if (!itemDescription) {
      setItemDescription(`${festival.name} Handcrafted Decor Collection`);
    }
    setActiveTab('studio');
  };

  return (
    <div className="app-container">
      {/* Header */}
      <header className="header-wrapper">
        <div className="brand-title">
          <Sparkles width={28} height={28} style={{ color: '#EC4899' }} />
          SellerFlow AI
          <span className="brand-badge">PRO MULTIMODAL v2.0</span>
        </div>

        <nav className="nav-tabs">
          <button
            className={`nav-button ${activeTab === 'studio' ? 'active' : ''}`}
            onClick={() => setActiveTab('studio')}
          >
            <Zap width={16} height={16} /> Studio
          </button>
          <button
            className={`nav-button ${activeTab === 'whatsapp' ? 'active' : ''}`}
            style={activeTab === 'whatsapp' ? { background: 'linear-gradient(135deg, #25D366 0%, #128C7E 100%)', borderColor: '#25D366', color: '#ffffff' } : { border: '1px solid rgba(37, 211, 102, 0.4)', color: '#25D366' }}
            onClick={() => setActiveTab('whatsapp')}
          >
            <MessageSquare width={16} height={16} /> WhatsApp Bot
            <span style={{ background: '#25D366', color: '#0b141a', fontSize: '10px', fontWeight: 'bold', padding: '1px 6px', borderRadius: '8px', marginLeft: '4px' }}>SHOPKEEPER</span>
          </button>
          <button
            className={`nav-button ${activeTab === 'calendar' ? 'active' : ''}`}
            onClick={() => setActiveTab('calendar')}
          >
            <Calendar width={16} height={16} /> Festival Calendar
          </button>
          <button
            className={`nav-button ${activeTab === 'analytics' ? 'active' : ''}`}
            onClick={() => setActiveTab('analytics')}
          >
            <BarChart3 width={16} height={16} /> Cost & Analytics
          </button>
        </nav>
      </header>

      {/* Upcoming Festival Hero Banner */}
      {nearestFestival && (
        <div className="festival-hero-banner">
          <div className="festival-hero-info">
            <h4>
              <Flame width={18} height={18} /> Up Next: {nearestFestival.name}
            </h4>
            <p>Target Category: {nearestFestival.category} — {nearestFestival.marketing_angle}</p>
          </div>
          <div className="days-tag">
            ⏳ {nearestFestival.days_until} days remaining
          </div>
        </div>
      )}

      {/* Error Alert */}
      {errorMessage && (
        <div style={{
          background: 'rgba(239, 68, 68, 0.15)',
          border: '1px solid rgba(239, 68, 68, 0.4)',
          color: '#FCA5A5',
          padding: '14px 20px',
          borderRadius: '12px',
          marginBottom: '24px',
          fontSize: '14px'
        }}>
          ⚠️ {errorMessage}
        </div>
      )}

      {/* TAB 1: STUDIO */}
      {activeTab === 'studio' && (
        <div className="studio-grid">
          {/* Controls Form */}
          <div className="glass-panel" style={{ padding: '24px' }}>
            <h3 style={{ fontFamily: 'var(--font-heading)', fontSize: '18px', marginBottom: '20px', display: 'flex', alignItems: 'center', gap: '8px' }}>
              <Sliders width={20} height={20} style={{ color: '#8B5CF6' }} /> Campaign Input Parameters
            </h3>

            {/* Photo Upload */}
            <div className="form-group">
              <label className="form-label">Step 1: Upload Product Photo (Optional)</label>
              {!filePreview ? (
                <label className="dropzone">
                  <input type="file" accept="image/*" onChange={handleFileChange} style={{ display: 'none' }} />
                  <Upload width={32} height={32} style={{ color: '#8B5CF6', margin: '0 auto 10px auto' }} />
                  <p style={{ fontSize: '14px', fontWeight: 600, color: 'var(--text-main)' }}>Click to upload product image</p>
                  <p style={{ fontSize: '12px', color: 'var(--text-muted)', marginTop: '4px' }}>PNG, JPG up to 10MB (CLIP AI auto-classifies photo)</p>
                </label>
              ) : (
                <div className="dropzone-preview">
                  <img src={filePreview} alt="Upload Preview" />
                  <button className="btn-remove-photo" onClick={clearFile} title="Remove image">✕</button>
                </div>
              )}
            </div>

            {/* Description */}
            <div className="form-group">
              <label className="form-label">Step 2: Item Description / Craft Details</label>
              <input
                type="text"
                className="text-input"
                placeholder="e.g. Handmade pink organza lotus diya arrangement"
                value={itemDescription}
                onChange={(e) => setItemDescription(e.target.value)}
              />
            </div>

            {/* Festival Selector */}
            <div className="form-group">
              <label className="form-label">Step 3: Target Festival / Occasion</label>
              <select
                className="select-input"
                value={selectedFestivalId}
                onChange={(e) => setSelectedFestivalId(e.target.value)}
              >
                {festivals.map((f) => (
                  <option key={f.id} value={f.id}>
                    {f.name} {typeof f.days_until === 'number' ? `(${f.days_until} days remaining)` : `(${f.days_until})`}
                  </option>
                ))}
              </select>
            </div>

            {/* Style Selector */}
            <div className="form-group">
              <label className="form-label">Step 4: Photography & Visual Aesthetics</label>
              <div className="style-selector">
                <div
                  className={`style-card ${selectedStyle === 'festive' ? 'selected' : ''}`}
                  onClick={() => setSelectedStyle('festive')}
                >
                  🪔 Festive Warmth
                </div>
                <div
                  className={`style-card ${selectedStyle === 'minimal' ? 'selected' : ''}`}
                  onClick={() => setSelectedStyle('minimal')}
                >
                  🤍 Minimal Studio
                </div>
                <div
                  className={`style-card ${selectedStyle === 'vibrant' ? 'selected' : ''}`}
                  onClick={() => setSelectedStyle('vibrant')}
                >
                  🎨 Vibrant Saturated
                </div>
                <div
                  className={`style-card ${selectedStyle === 'editorial' ? 'selected' : ''}`}
                  onClick={() => setSelectedStyle('editorial')}
                >
                  👑 Royal Editorial
                </div>
              </div>
            </div>

            {/* Generate Button */}
            <button
              className="btn-generate"
              onClick={runPipeline}
              disabled={isProcessing}
            >
              {isProcessing ? (
                <>
                  <div className="spinner"></div> Generating AI Package...
                </>
              ) : (
                <>
                  <Sparkles width={20} height={20} /> Generate Complete Campaign
                </>
              )}
            </button>
          </div>

          {/* Results Showcase Area */}
          <div>
            {isProcessing && (
              <div className="glass-panel" style={{ padding: '40px', textAlign: 'center' }}>
                <div className="spinner" style={{ width: '40px', height: '40px', margin: '0 auto 20px auto', borderWidth: '4px' }}></div>
                <h3 style={{ fontFamily: 'var(--font-heading)', fontSize: '20px', marginBottom: '8px' }}>
                  Processing Multimodal Campaign
                </h3>
                <p style={{ fontSize: '14px', color: '#A7F3D0', fontWeight: 600 }}>{processingStep}</p>
              </div>
            )}

            {!isProcessing && !result && (
              <div className="glass-panel" style={{ padding: '60px 40px', textAlign: 'center' }}>
                <ImageIcon width={48} height={48} style={{ color: 'rgba(255, 255, 255, 0.2)', margin: '0 auto 16px auto' }} />
                <h3 style={{ fontFamily: 'var(--font-heading)', fontSize: '20px', color: 'var(--text-muted)' }}>
                  Ready to Synthesize Campaign
                </h3>
                <p style={{ fontSize: '14px', color: 'var(--text-dim)', maxWidth: '420px', margin: '8px auto 0 auto' }}>
                  Upload a photo or enter a product description, choose your target festival theme, and click Generate to produce high-res visuals and social media copy.
                </p>
              </div>
            )}

            {!isProcessing && result && (
              <div>
                {/* Detected Badges */}
                <div style={{ display: 'flex', gap: '10px', flexWrap: 'wrap', marginBottom: '16px' }}>
                  <div style={{ background: 'rgba(16, 185, 129, 0.15)', border: '1px solid rgba(16, 185, 129, 0.3)', color: '#6EE7B7', padding: '6px 12px', borderRadius: '20px', fontSize: '12px', fontWeight: 600, display: 'flex', alignItems: 'center', gap: '6px' }}>
                    <ShieldCheck width={14} height={14} /> Tag: {result.detected_category} ({Math.round(result.confidence * 100)}%)
                  </div>
                  <div style={{ background: 'rgba(245, 158, 11, 0.15)', border: '1px solid rgba(245, 158, 11, 0.3)', color: '#FDE047', padding: '6px 12px', borderRadius: '20px', fontSize: '12px', fontWeight: 600, display: 'flex', alignItems: 'center', gap: '6px' }}>
                    <Flame width={14} height={14} /> Festival: {result.matched_festival.name}
                  </div>
                  <div style={{ background: 'rgba(139, 92, 246, 0.15)', border: '1px solid rgba(139, 92, 246, 0.3)', color: '#C4B5FD', padding: '6px 12px', borderRadius: '20px', fontSize: '12px', fontWeight: 600, display: 'flex', alignItems: 'center', gap: '6px' }}>
                    <Clock width={14} height={14} /> Execution: {result.execution_time_sec}s
                  </div>
                </div>

                {/* Visual Images Comparison Grid */}
                <div className="visual-comparison-grid">
                  <div className="visual-box">
                    <div className="visual-tag">INPUT / REFERENCE PHOTO</div>
                    {filePreview ? (
                      <img src={filePreview} alt="Original" />
                    ) : (
                      <div style={{ textTransform: 'uppercase', fontSize: '12px', color: 'var(--text-dim)', textAlign: 'center', padding: '20px' }}>
                        Text Prompt Reference
                      </div>
                    )}
                  </div>

                  <div className="visual-box">
                    <div className="visual-tag" style={{ background: 'var(--accent-gradient)' }}>AI GENERATED VISUAL</div>
                    {result.generated_image_base64 ? (
                      <img src={`data:image/jpeg;base64,${result.generated_image_base64}`} alt="AI Generated Visual" />
                    ) : (
                      <div style={{ textAlign: 'center', padding: '20px', color: 'var(--text-muted)' }}>
                        <p style={{ fontSize: '12px', marginBottom: '8px' }}>Visual Prompt Formulated:</p>
                        <p style={{ fontSize: '11px', fontStyle: 'italic', color: '#A7F3D0' }}>"{result.prompt_used}"</p>
                      </div>
                    )}
                  </div>
                </div>

                {/* Captions Output Card */}
                <div className="caption-card">
                  <div className="caption-tab-nav">
                    <button
                      className={`caption-tab-btn ${activeCaptionTab === 'instagram' ? 'active' : ''}`}
                      onClick={() => setActiveCaptionTab('instagram')}
                    >
                      📸 Instagram Post
                    </button>
                    <button
                      className={`caption-tab-btn ${activeCaptionTab === 'whatsapp' ? 'active' : ''}`}
                      onClick={() => setActiveCaptionTab('whatsapp')}
                    >
                      💬 WhatsApp Broadcast
                    </button>
                    <button
                      className={`caption-tab-btn ${activeCaptionTab === 'listing' ? 'active' : ''}`}
                      onClick={() => setActiveCaptionTab('listing')}
                    >
                      🛍️ E-Commerce Listing
                    </button>
                  </div>

                  <div className="caption-content-box">
                    {result.captions[activeCaptionTab]}
                  </div>

                  <button
                    className="btn-copy"
                    onClick={() => copyToClipboard(result.captions[activeCaptionTab])}
                  >
                    {copiedState ? <Check width={16} height={16} style={{ color: '#10B981' }} /> : <Copy width={16} height={16} />}
                    {copiedState ? 'Copied to Clipboard!' : 'Copy Copywriting text'}
                  </button>
                </div>
              </div>
            )}
          </div>
        </div>
      )}

      {/* TAB 2: FESTIVAL CALENDAR */}
      {activeTab === 'calendar' && (
        <div>
          <h2 style={{ fontFamily: 'var(--font-heading)', fontSize: '22px', marginBottom: '8px' }}>
            Shopping Festival Marketing Calendar
          </h2>
          <p style={{ fontSize: '14px', color: 'var(--text-muted)', marginBottom: '24px' }}>
            Discover upcoming festive seasons, tailor your product themes, and launch automated campaigns ahead of peak buyer demand.
          </p>

          <div className="festival-grid">
            {festivals.map((f) => (
              <div key={f.id} className="glass-panel glass-panel-interactive festival-card">
                <div>
                  <div className="festival-card-header">
                    <div>
                      <div className="festival-name">{f.name}</div>
                      <div className="festival-date">Target Date: {f.target_date}</div>
                    </div>
                    <div className="days-tag" style={{ background: f.days_until <= 30 ? 'rgba(236, 72, 153, 0.2)' : 'rgba(255, 255, 255, 0.08)' }}>
                      {f.days_until} days left
                    </div>
                  </div>

                  <p style={{ fontSize: '13px', color: 'var(--text-main)', marginBottom: '8px', fontWeight: 500 }}>
                    💡 {f.marketing_angle}
                  </p>

                  <div className="palette-swatches">
                    {f.color_palette.map((color, i) => (
                      <div key={i} className="swatch" style={{ background: color }} title={color}></div>
                    ))}
                  </div>

                  <div style={{ display: 'flex', gap: '6px', flexWrap: 'wrap', margin: '10px 0' }}>
                    {f.hashtags.slice(0, 3).map((tag, idx) => (
                      <span key={idx} style={{ fontSize: '11px', background: 'rgba(255,255,255,0.06)', padding: '2px 8px', borderRadius: '4px', color: 'var(--text-muted)' }}>
                        {tag}
                      </span>
                    ))}
                  </div>
                </div>

                <button
                  className="btn-copy"
                  style={{ width: '100%', justifyContent: 'center', marginTop: '16px' }}
                  onClick={() => launchFestivalCampaign(f)}
                >
                  Launch Campaign in Studio <ArrowRight width={14} height={14} />
                </button>
              </div>
            ))}
          </div>
        </div>
      )}

      {/* TAB 3: ANALYTICS & COST TRACKER */}
      {activeTab === 'analytics' && (
        <div>
          <h2 style={{ fontFamily: 'var(--font-heading)', fontSize: '22px', marginBottom: '8px' }}>
            Cost & Cloud Execution Analytics
          </h2>
          <p style={{ fontSize: '14px', color: 'var(--text-muted)', marginBottom: '24px' }}>
            Track system runs, zero-cost Hugging Face free tier metrics, and calculated commercial API cost savings.
          </p>

          <div className="stats-grid">
            <div className="stat-card">
              <div className="stat-title">Total Campaign Runs</div>
              <div className="stat-value">{analytics ? analytics.total_runs : 0}</div>
              <div className="stat-sub">Executed pipeline workflows</div>
            </div>

            <div className="stat-card">
              <div className="stat-title">Actual HF Cloud Cost</div>
              <div className="stat-value" style={{ color: '#10B981' }}>$0.00</div>
              <div className="stat-sub">100% Free Inference Tier</div>
            </div>

            <div className="stat-card">
              <div className="stat-title">Commercial API Money Saved</div>
              <div className="stat-value" style={{ color: '#F472B6' }}>
                ${analytics ? analytics.commercial_cost_saved_usd : '0.00'}
              </div>
              <div className="stat-sub">VS DALL-E 3 & GPT-4o baselines</div>
            </div>
          </div>

          {/* Model Fleet Table */}
          <div className="glass-panel" style={{ padding: '24px', marginBottom: '32px' }}>
            <h3 style={{ fontFamily: 'var(--font-heading)', fontSize: '16px', marginBottom: '16px' }}>
              🤖 AI Model Engine Fleet
            </h3>
            <table className="data-table">
              <thead>
                <tr>
                  <th>Pipeline Task</th>
                  <th>Model Identifier</th>
                  <th>Unit Cost</th>
                </tr>
              </thead>
              <tbody>
                {analytics && analytics.models_used.map((m, idx) => (
                  <tr key={idx}>
                    <td>{m.step}</td>
                    <td style={{ fontFamily: 'monospace', color: '#C4B5FD' }}>{m.model}</td>
                    <td style={{ color: '#10B981', fontWeight: 600 }}>{m.cost}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>

          {/* History Log Table */}
          <div className="glass-panel" style={{ padding: '24px' }}>
            <h3 style={{ fontFamily: 'var(--font-heading)', fontSize: '16px', marginBottom: '16px' }}>
              📜 Recent Campaign History Log
            </h3>
            <table className="data-table">
              <thead>
                <tr>
                  <th>Run ID</th>
                  <th>Timestamp</th>
                  <th>Product Category</th>
                  <th>Festival</th>
                  <th>Style</th>
                  <th>Cost</th>
                </tr>
              </thead>
              <tbody>
                {history.map((h) => (
                  <tr key={h.id}>
                    <td style={{ fontWeight: 700 }}>#{h.id}</td>
                    <td style={{ color: 'var(--text-muted)' }}>{h.created_at.replace('T', ' ').substring(0, 19)}</td>
                    <td style={{ color: '#FDBA74' }}>{h.item_description || h.detected_category}</td>
                    <td>{h.festival_name}</td>
                    <td style={{ textTransform: 'capitalize' }}>{h.style}</td>
                    <td style={{ color: '#10B981', fontWeight: 600 }}>$0.00</td>
                  </tr>
                ))}
                {history.length === 0 && (
                  <tr>
                    <td colSpan={6} style={{ textAlign: 'center', color: 'var(--text-dim)', padding: '24px' }}>
                      No campaign runs recorded yet. Generate your first campaign in the Studio tab!
                    </td>
                  </tr>
                )}
              </tbody>
            </table>
          </div>
        </div>
      )}

      {/* TAB: WHATSAPP BOT SIMULATOR FOR SHOPKEEPERS */}
      {activeTab === 'whatsapp' && <WhatsAppBotSimulator />}
    </div>
  );
}
