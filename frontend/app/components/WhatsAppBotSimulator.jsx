'use client';

import { useState, useRef, useEffect } from 'react';
import {
  MessageSquare,
  Send,
  Image as ImageIcon,
  Check,
  CheckCheck,
  Smartphone,
  Copy,
  Sparkles,
  RefreshCw,
  Zap,
  HelpCircle,
  Calendar,
  Layers,
  ArrowRight,
  Shield,
  Link,
  Bot
} from 'lucide-react';

const API_BASE = (process.env.NEXT_PUBLIC_API_BASE_URL || 'http://127.0.0.1:8000').replace(/\/+$/, '');

const SAMPLE_PRESETS = [
  {
    name: '🪔 Brass Diya Set',
    text: 'Handcrafted Brass Diya Set of 4 for Diwali',
    img: 'https://images.unsplash.com/photo-1605379399642-870262d3d051?w=500&auto=format&fit=crop&q=80'
  },
  {
    name: '🦚 Peacock Wall Hanging',
    text: 'Handmade Peacock Rangoli Wall Decoration',
    img: 'https://images.unsplash.com/photo-1579783902614-a3fb3927b675?w=500&auto=format&fit=crop&q=80'
  },
  {
    name: '🌸 Flower Garland',
    text: 'Artificial Marigold Flower Garland for Pooja',
    img: 'https://images.unsplash.com/photo-1513519245088-0e12902e5a38?w=500&auto=format&fit=crop&q=80'
  }
];

export default function WhatsAppBotSimulator() {
  const [messages, setMessages] = useState([
    {
      id: 1,
      sender: 'bot',
      text: `👋 *Namaste! Welcome to SellerFlow AI WhatsApp Bot* 🛍️\n\nI am your instant AI Assistant to turn your shop items into high-selling social media posts & WhatsApp broadcasts!\n\n👇 *Reply with a number or click a button:* \n\n1️⃣ *Festivals* — View upcoming festival calendar\n2️⃣ *Catalog* — See your recent created posts\n3️⃣ *Caption [Item]* — Generate sales copy\n4️⃣ *Help* — Show menu\n\n📸 *Or send a photo of your item* and I'll do everything automatically!`,
      time: '12:00 PM',
      quick_buttons: ['📸 Send Photo', '1 Festivals', '2 View Catalog']
    }
  ]);

  const [inputMessage, setInputMessage] = useState('');
  const [selectedImage, setSelectedImage] = useState(null);
  const [imagePreview, setImagePreview] = useState(null);
  const [isTyping, setIsTyping] = useState(false);
  const [activeSubTab, setActiveSubTab] = useState('simulator');
  const [copiedId, setCopiedId] = useState(null);

  const chatEndRef = useRef(null);
  const fileInputRef = useRef(null);

  useEffect(() => {
    chatEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  }, [messages, isTyping]);

  const handleImageSelect = (e) => {
    const file = e.target.files[0];
    if (file) {
      setSelectedImage(file);
      const reader = new FileReader();
      reader.onloadend = () => {
        setImagePreview(reader.result);
      };
      reader.readAsDataURL(file);
    }
  };

  const handleSendMessage = async (customText = null, sampleImg = null) => {
    const textToSend = customText !== null ? customText : inputMessage;
    const imgToSend = sampleImg || imagePreview;

    if (!textToSend.trim() && !imgToSend) return;

    const userMsg = {
      id: Date.now(),
      sender: 'user',
      text: textToSend,
      image: imgToSend,
      time: new Date().toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' })
    };

    setMessages((prev) => [...prev, userMsg]);
    setInputMessage('');
    setImagePreview(null);
    setSelectedImage(null);
    setIsTyping(true);

    try {
      const payload = {
        incoming_text: textToSend || null,
        image_base64: imgToSend || null,
        sender_phone: '+919876543210',
        style: 'festive'
      };

      const res = await fetch(`${API_BASE}/whatsapp/simulate`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(payload)
      });

      if (!res.ok) {
        throw new Error('Failed to get bot response');
      }

      const data = await res.json();

      let botImage = null;
      if (data.image_base64) {
        botImage = data.image_base64.startsWith('data:')
          ? data.image_base64
          : `data:image/jpeg;base64,${data.image_base64}`;
      }

      const botMsg = {
        id: Date.now() + 1,
        sender: 'bot',
        text: data.reply_text || 'Message received!',
        image: botImage,
        captions: data.captions,
        quick_buttons: data.quick_buttons || ['📸 Send Photo', '1 Festivals', '2 View Catalog'],
        time: new Date().toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' })
      };

      setMessages((prev) => [...prev, botMsg]);
    } catch (err) {
      setMessages((prev) => [
        ...prev,
        {
          id: Date.now() + 1,
          sender: 'bot',
          text: `⚠️ *SellerFlow AI Notice:* Could not connect to backend server. Make sure \`python main.py\` is running on port 8000.\n\nFallback preview: Your message "${textToSend}" was received!`,
          time: new Date().toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' })
        }
      ]);
    } finally {
      setIsTyping(false);
    }
  };

  const handleQuickButtonClick = (btnText) => {
    if (btnText.includes('Send Photo')) {
      fileInputRef.current?.click();
    } else {
      handleSendMessage(btnText);
    }
  };

  const copyToClipboard = (text, id) => {
    navigator.clipboard.writeText(text);
    setCopiedId(id);
    setTimeout(() => setCopiedId(null), 2000);
  };

  return (
    <div style={{ display: 'grid', gridTemplateColumns: '1fr 420px', gap: '24px', alignItems: 'start' }}>
      {/* LEFT: WHATSAPP SMARTPHONE INTERACTIVE SIMULATOR */}
      <div
        style={{
          background: 'linear-gradient(145deg, #111b21 0%, #0b141a 100%)',
          borderRadius: '24px',
          border: '1px solid rgba(255, 255, 255, 0.1)',
          boxShadow: '0 20px 40px rgba(0,0,0,0.6)',
          overflow: 'hidden',
          display: 'flex',
          flexDirection: 'column',
          height: '740px'
        }}
      >
        {/* Phone Header */}
        <div
          style={{
            background: '#202c33',
            padding: '14px 20px',
            display: 'flex',
            alignItems: 'center',
            gap: '14px',
            borderBottom: '1px solid rgba(255, 255, 255, 0.05)'
          }}
        >
          <div style={{ position: 'relative' }}>
            <div
              style={{
                width: '42px',
                height: '42px',
                borderRadius: '50%',
                background: 'linear-gradient(135deg, #25D366 0%, #128C7E 100%)',
                display: 'flex',
                alignItems: 'center',
                justifyContent: 'center',
                color: '#fff',
                fontWeight: 'bold',
                fontSize: '18px'
              }}
            >
              🛍️
            </div>
            <div
              style={{
                position: 'absolute',
                bottom: '1px',
                right: '1px',
                width: '12px',
                height: '12px',
                borderRadius: '50%',
                background: '#25D366',
                border: '2px solid #202c33'
              }}
            />
          </div>
          <div style={{ flex: 1 }}>
            <div style={{ color: '#e9edef', fontWeight: '600', fontSize: '15px', display: 'flex', alignItems: 'center', gap: '6px' }}>
              SellerFlow Dukaan Bot
              <span style={{ fontSize: '10px', background: '#25D366', color: '#0b141a', padding: '2px 6px', borderRadius: '10px', fontWeight: 'bold' }}>
                VERIFIED AI
              </span>
            </div>
            <div style={{ color: '#8696a0', fontSize: '12px' }}>
              {isTyping ? 'typing...' : 'Online | WhatsApp Shopkeeper Assistant'}
            </div>
          </div>
        </div>

        {/* WhatsApp Chat Body */}
        <div
          style={{
            flex: 1,
            padding: '16px',
            overflowY: 'auto',
            backgroundColor: '#0b141a',
            backgroundImage: 'url("https://user-images.githubusercontent.com/15075759/28719144-86dc0f70-73b1-11e7-83c6-d49a65b1a9d0.png")',
            display: 'flex',
            flexDirection: 'column',
            gap: '14px'
          }}
        >
          <div style={{ textAlign: 'center', margin: '8px 0' }}>
            <span
              style={{
                background: '#182229',
                color: '#8696a0',
                fontSize: '11px',
                padding: '4px 12px',
                borderRadius: '8px',
                textTransform: 'uppercase',
                letterSpacing: '0.5px'
              }}
            >
              🔒 End-to-end encrypted AI Shopkeeper Assistant
            </span>
          </div>

          {messages.map((msg) => (
            <div
              key={msg.id}
              style={{
                alignSelf: msg.sender === 'user' ? 'flex-end' : 'flex-start',
                maxWidth: '85%',
                display: 'flex',
                flexDirection: 'column',
                gap: '4px'
              }}
            >
              <div
                style={{
                  background: msg.sender === 'user' ? '#005c4b' : '#202c33',
                  color: '#e9edef',
                  borderRadius: msg.sender === 'user' ? '12px 12px 0 12px' : '12px 12px 12px 0',
                  padding: '10px 14px',
                  boxShadow: '0 1px 2px rgba(0,0,0,0.3)',
                  fontSize: '14px',
                  lineHeight: '1.5',
                  whiteSpace: 'pre-wrap',
                  position: 'relative'
                }}
              >
                {msg.image && (
                  <div style={{ marginBottom: '8px', borderRadius: '8px', overflow: 'hidden' }}>
                    <img
                      src={msg.image}
                      alt="Uploaded or Generated"
                      style={{ width: '100%', maxHeight: '240px', objectFit: 'cover', borderRadius: '8px' }}
                    />
                  </div>
                )}
                <div>{msg.text}</div>

                <div
                  style={{
                    display: 'flex',
                    alignItems: 'center',
                    justifyContent: 'flex-end',
                    gap: '4px',
                    marginTop: '4px',
                    fontSize: '10px',
                    color: msg.sender === 'user' ? '#70c5b5' : '#8696a0'
                  }}
                >
                  <span>{msg.time}</span>
                  {msg.sender === 'user' && <CheckCheck width={14} height={14} style={{ color: '#53bdeb' }} />}
                </div>
              </div>

              {/* Bot Copy Button if caption available */}
              {msg.sender === 'bot' && msg.text && msg.text.includes('WhatsApp Broadcast Message') && (
                <button
                  onClick={() => copyToClipboard(msg.text, msg.id)}
                  style={{
                    alignSelf: 'flex-start',
                    background: '#182229',
                    border: '1px solid #25D366',
                    color: '#25D366',
                    fontSize: '12px',
                    padding: '4px 10px',
                    borderRadius: '6px',
                    cursor: 'pointer',
                    display: 'flex',
                    alignItems: 'center',
                    gap: '6px',
                    marginTop: '2px'
                  }}
                >
                  {copiedId === msg.id ? <Check width={12} height={12} /> : <Copy width={12} height={12} />}
                  {copiedId === msg.id ? 'Copied WhatsApp Text!' : '📋 Copy Text to Share'}
                </button>
              )}

              {/* Quick Action Pills */}
              {msg.sender === 'bot' && msg.quick_buttons && (
                <div style={{ display: 'flex', flexWrap: 'wrap', gap: '6px', marginTop: '6px' }}>
                  {msg.quick_buttons.map((btn, idx) => (
                    <button
                      key={idx}
                      onClick={() => handleQuickButtonClick(btn)}
                      style={{
                        background: 'rgba(37, 211, 102, 0.15)',
                        border: '1px solid rgba(37, 211, 102, 0.4)',
                        color: '#25D366',
                        fontSize: '12px',
                        fontWeight: '500',
                        padding: '6px 12px',
                        borderRadius: '16px',
                        cursor: 'pointer',
                        transition: 'all 0.2s'
                      }}
                    >
                      {btn}
                    </button>
                  ))}
                </div>
              )}
            </div>
          ))}

          {isTyping && (
            <div
              style={{
                alignSelf: 'flex-start',
                background: '#202c33',
                color: '#25D366',
                borderRadius: '12px',
                padding: '8px 14px',
                fontSize: '13px',
                display: 'flex',
                alignItems: 'center',
                gap: '8px'
              }}
            >
              <Sparkles width={14} height={14} className="animate-spin" />
              <span>SellerFlow AI is analyzing photo & creating post...</span>
            </div>
          )}

          <div ref={chatEndRef} />
        </div>

        {/* Selected Image Preview before sending */}
        {imagePreview && (
          <div
            style={{
              background: '#182229',
              padding: '8px 16px',
              display: 'flex',
              alignItems: 'center',
              justifyContent: 'space-between',
              borderTop: '1px solid rgba(255, 255, 255, 0.05)'
            }}
          >
            <div style={{ display: 'flex', alignItems: 'center', gap: '10px' }}>
              <img src={imagePreview} alt="Preview" style={{ width: '36px', height: '36px', borderRadius: '6px', objectFit: 'cover' }} />
              <span style={{ color: '#e9edef', fontSize: '13px' }}>Product photo attached</span>
            </div>
            <button
              onClick={() => {
                setImagePreview(null);
                setSelectedImage(null);
              }}
              style={{ background: 'none', border: 'none', color: '#ef4444', cursor: 'pointer', fontSize: '12px' }}
            >
              ✕ Remove
            </button>
          </div>
        )}

        {/* WhatsApp Input Bar */}
        <div
          style={{
            background: '#202c33',
            padding: '10px 14px',
            display: 'flex',
            alignItems: 'center',
            gap: '10px'
          }}
        >
          <input
            type="file"
            ref={fileInputRef}
            onChange={handleImageSelect}
            accept="image/*"
            style={{ display: 'none' }}
          />

          <button
            onClick={() => fileInputRef.current?.click()}
            title="Attach Product Photo"
            style={{
              background: 'none',
              border: 'none',
              color: '#8696a0',
              cursor: 'pointer',
              display: 'flex',
              alignItems: 'center',
              padding: '4px'
            }}
          >
            <ImageIcon width={22} height={22} style={{ color: '#25D366' }} />
          </button>

          <input
            type="text"
            placeholder="Type item name or reply 1, 2, 3..."
            value={inputMessage}
            onChange={(e) => setInputMessage(e.target.value)}
            onKeyDown={(e) => e.key === 'Enter' && handleSendMessage()}
            style={{
              flex: 1,
              background: '#2a3942',
              border: 'none',
              borderRadius: '8px',
              padding: '10px 14px',
              color: '#e9edef',
              fontSize: '14px',
              outline: 'none'
            }}
          />

          <button
            onClick={() => handleSendMessage()}
            style={{
              background: '#25D366',
              border: 'none',
              borderRadius: '50%',
              width: '38px',
              height: '38px',
              display: 'flex',
              alignItems: 'center',
              justifyContent: 'center',
              color: '#0b141a',
              cursor: 'pointer',
              flexShrink: 0
            }}
          >
            <Send width={18} height={18} />
          </button>
        </div>
      </div>

      {/* RIGHT SIDE: SHOPKEEPER PRESETS & WEBHOOK SETUP GUIDE */}
      <div style={{ display: 'flex', flexDirection: 'column', gap: '20px' }}>
        {/* Sample Try-It Presets */}
        <div className="glass-panel" style={{ padding: '20px' }}>
          <h4 style={{ color: '#F3F4F6', margin: '0 0 12px 0', fontSize: '15px', display: 'flex', alignItems: 'center', gap: '8px' }}>
            <Zap width={18} height={18} style={{ color: '#25D366' }} />
            Try Quick Shopkeeper Presets
          </h4>
          <p style={{ color: '#9CA3AF', fontSize: '13px', margin: '0 0 14px 0' }}>
            Click any sample shop product below to simulate sending a photo to the WhatsApp bot instantly:
          </p>

          <div style={{ display: 'flex', flexDirection: 'column', gap: '10px' }}>
            {SAMPLE_PRESETS.map((preset, idx) => (
              <div
                key={idx}
                onClick={() => handleSendMessage(preset.text, preset.img)}
                style={{
                  background: 'rgba(255, 255, 255, 0.03)',
                  border: '1px solid rgba(255, 255, 255, 0.08)',
                  borderRadius: '12px',
                  padding: '10px 12px',
                  display: 'flex',
                  alignItems: 'center',
                  gap: '12px',
                  cursor: 'pointer',
                  transition: 'all 0.2s'
                }}
                onMouseEnter={(e) => (e.currentTarget.style.borderColor = '#25D366')}
                onMouseLeave={(e) => (e.currentTarget.style.borderColor = 'rgba(255, 255, 255, 0.08)')}
              >
                <img src={preset.img} alt={preset.name} style={{ width: '40px', height: '40px', borderRadius: '8px', objectFit: 'cover' }} />
                <div style={{ flex: 1 }}>
                  <div style={{ color: '#E5E7EB', fontWeight: '600', fontSize: '13px' }}>{preset.name}</div>
                  <div style={{ color: '#9CA3AF', fontSize: '11px' }}>{preset.text}</div>
                </div>
                <ArrowRight width={14} height={14} style={{ color: '#25D366' }} />
              </div>
            ))}
          </div>
        </div>

        {/* Easy Features Guide */}
        <div className="glass-panel" style={{ padding: '20px' }}>
          <h4 style={{ color: '#F3F4F6', margin: '0 0 12px 0', fontSize: '15px', display: 'flex', alignItems: 'center', gap: '8px' }}>
            <HelpCircle width={18} height={18} style={{ color: '#EC4899' }} />
            Why Shopkeepers Love SellerFlow WhatsApp Bot
          </h4>

          <ul style={{ paddingLeft: '20px', margin: 0, color: '#D1D5DB', fontSize: '13px', lineHeight: '1.8' }}>
            <li><strong>Zero Learning Curve:</strong> Shopkeepers just snap a photo on WhatsApp as usual.</li>
            <li><strong>AI Category Match:</strong> Automatic CLIP detection of craft/festive products.</li>
            <li><strong>Festival Backdrop:</strong> FLUX AI generates high-converting festive studio banners.</li>
            <li><strong>Direct Copy-Paste:</strong> WhatsApp broadcast sales text generated with price tags [₹XXX] & emojis.</li>
          </ul>
        </div>

        {/* Integration Credentials / Live Webhook Box */}
        <div className="glass-panel" style={{ padding: '20px' }}>
          <h4 style={{ color: '#F3F4F6', margin: '0 0 12px 0', fontSize: '15px', display: 'flex', alignItems: 'center', gap: '8px' }}>
            <Shield width={18} height={18} style={{ color: '#3B82F6' }} />
            Live WhatsApp Webhook Setup
          </h4>

          <div style={{ display: 'flex', flexDirection: 'column', gap: '10px', fontSize: '12px' }}>
            <div>
              <div style={{ color: '#9CA3AF', marginBottom: '2px' }}>Meta WhatsApp Webhook URL:</div>
              <code style={{ background: '#1F2937', color: '#10B981', padding: '6px 10px', borderRadius: '6px', display: 'block', wordBreak: 'break-all' }}>
                {`${API_BASE}/whatsapp/webhook`}
              </code>
            </div>

            <div>
              <div style={{ color: '#9CA3AF', marginBottom: '2px' }}>Verify Token:</div>
              <code style={{ background: '#1F2937', color: '#F59E0B', padding: '6px 10px', borderRadius: '6px', display: 'block' }}>
                sellerflow_secret_token
              </code>
            </div>

            <div>
              <div style={{ color: '#9CA3AF', marginBottom: '2px' }}>Twilio WhatsApp Webhook:</div>
              <code style={{ background: '#1F2937', color: '#60A5FA', padding: '6px 10px', borderRadius: '6px', display: 'block' }}>
                {`${API_BASE}/whatsapp/twilio`}
              </code>
            </div>
          </div>
        </div>
      </div>
    </div>
  );
}
