import React, { useState, useEffect } from 'react';
import { 
  Flame, 
  Github, 
  Globe, 
  Newspaper, 
  Brain, 
  TrendingUp, 
  Filter, 
  Download, 
  Copy, 
  Search,
  RefreshCw,
  Menu,
  X,
  Zap,
  ArrowUpRight,
  MessageSquare,
  Star,
  Heart,
  ExternalLink,
  Clock,
  BarChart3,
  LogIn,
  LogOut,
  User
} from 'lucide-react';
import { supabase, signInWithGoogle, signOut, onAuthStateChange } from './lib/supabase';

// Virality Badge Component
const ViralityBadge = ({ score }) => {
  let colorClass = "bg-gray-500";
  let iconColor = "text-gray-200";
  
  if (score >= 90) {
    colorClass = "bg-rose-600 shadow-[0_0_15px_rgba(225,29,72,0.6)]";
    iconColor = "text-white animate-pulse";
  } else if (score >= 75) {
    colorClass = "bg-orange-500";
    iconColor = "text-white";
  } else if (score >= 50) {
    colorClass = "bg-yellow-500";
    iconColor = "text-white";
  } else {
    colorClass = "bg-blue-500";
    iconColor = "text-white";
  }

  return (
    <div className={`flex flex-col items-center justify-center w-16 h-16 rounded-xl ${colorClass} text-white font-bold shrink-0 transition-all duration-300`}>
      <Flame className={`w-5 h-5 mb-1 ${iconColor}`} fill="currentColor" />
      <span className="text-lg leading-none">{score}</span>
    </div>
  );
};

// Source Icon Component
const SourceIcon = ({ source }) => {
  switch (source) {
    case 'github': return <Github className="w-4 h-4 text-white" />;
    case 'producthunt': return <div className="w-4 h-4 font-bold text-orange-500 bg-white rounded-full flex items-center justify-center text-[10px]">P</div>;
    case 'huggingface': return <Brain className="w-4 h-4 text-yellow-400" />;
    case 'news': return <Newspaper className="w-4 h-4 text-blue-400" />;
    default: return <Globe className="w-4 h-4 text-gray-400" />;
  }
};

// Get display name for source
const getSourceDisplay = (source) => {
  const names = {
    'github': 'GitHub',
    'producthunt': 'Product Hunt',
    'huggingface': 'Hugging Face',
    'news': 'News'
  };
  return names[source] || source;
};

// Format large numbers
const formatNumber = (num) => {
  if (num >= 1000000) return (num / 1000000).toFixed(1) + 'M';
  if (num >= 1000) return (num / 1000).toFixed(1) + 'k';
  return num?.toString() || '0';
};

// Get delta display for item
const getDelta = (item) => {
  if (item.source === 'github') {
    return item.stars_today ? `+${item.stars_today} stars` : `${formatNumber(item.stars)} stars`;
  }
  if (item.source === 'huggingface') {
    return `${formatNumber(item.downloads)} downloads`;
  }
  if (item.source === 'producthunt') {
    return `${item.upvotes} upvotes`;
  }
  if (item.source === 'news') {
    return item.points ? `${item.points} points` : item.news_source;
  }
  return '';
};

// Get tags for item
const getTags = (item) => {
  if (item.source === 'github') {
    return [item.language, item.is_ai_related ? 'AI' : null].filter(Boolean);
  }
  if (item.source === 'huggingface') {
    return [item.model_type, item.pipeline_tag].filter(Boolean).slice(0, 2);
  }
  if (item.source === 'news') {
    return item.entities?.slice(0, 3) || [];
  }
  return item.topics?.slice(0, 3) || [];
};

// Get title for item
const getTitle = (item) => {
  return item.name || item.title || item.model_id || item.full_name || 'Unknown';
};

// Get description for item
const getDescription = (item) => {
  return item.description || item.tagline || item.summary || '';
};

// Get platform display
const getPlatform = (item) => {
  if (item.source === 'github') return 'GitHub';
  if (item.source === 'huggingface') return 'Hugging Face';
  if (item.source === 'producthunt') return 'Product Hunt';
  if (item.source === 'news') return item.news_source || 'News';
  return item.source;
};

// Card Component
const Card = ({ item, rank, onClick }) => {
  const viralityScore = Math.min(Math.round(item.virality_score / 20), 100); // Normalize to 0-100
  
  return (
    <div 
      onClick={() => window.open(item.url, '_blank')}
      className="group bg-slate-800/50 hover:bg-slate-800 border border-slate-700 hover:border-indigo-500/50 rounded-xl p-4 transition-all duration-200 cursor-pointer flex gap-4 items-start relative overflow-hidden"
    >
      {/* Hover Glow Effect */}
      <div className="absolute top-0 left-0 w-1 h-full bg-transparent group-hover:bg-indigo-500 transition-all duration-200" />

      {/* Rank/Virality */}
      <ViralityBadge score={viralityScore} />

      {/* Content */}
      <div className="flex-1 min-w-0">
        <div className="flex items-center gap-2 mb-1 text-xs font-medium text-slate-400">
          <span className="flex items-center gap-1 bg-slate-700/50 px-2 py-0.5 rounded-full border border-slate-600">
            <SourceIcon source={item.source} />
            {getPlatform(item)}
          </span>
          <span>•</span>
          <span>#{rank}</span>
          <span className="ml-auto text-emerald-400 flex items-center gap-0.5">
            <TrendingUp className="w-3 h-3" />
            {getDelta(item)}
          </span>
        </div>
        
        <h3 className="text-lg font-bold text-slate-100 mb-1 group-hover:text-indigo-300 transition-colors truncate">
          {getTitle(item)}
        </h3>
        
        <p className="text-slate-400 text-sm line-clamp-2 mb-3">
          {getDescription(item)}
        </p>

        <div className="flex flex-wrap gap-2">
          {getTags(item).map((tag, idx) => (
            <span key={idx} className="text-xs px-2 py-1 rounded-md bg-slate-900/50 text-indigo-400 border border-slate-700/50">
              #{tag}
            </span>
          ))}
        </div>
      </div>

      {/* Quick Actions (Hover Only) */}
      <div className="absolute right-4 top-4 opacity-0 group-hover:opacity-100 transition-opacity flex gap-2">
        <button 
          onClick={(e) => {
            e.stopPropagation();
            navigator.clipboard.writeText(`${getTitle(item)}: ${getDescription(item)} ${item.url}`);
          }}
          className="p-2 bg-slate-700 hover:bg-slate-600 rounded-lg text-slate-200" 
          title="Copy Summary"
        >
          <Copy className="w-4 h-4" />
        </button>
        <button 
          onClick={(e) => {
            e.stopPropagation();
            window.open(item.url, '_blank');
          }}
          className="p-2 bg-slate-700 hover:bg-slate-600 rounded-lg text-slate-200" 
          title="Open Source"
        >
          <ArrowUpRight className="w-4 h-4" />
        </button>
      </div>
    </div>
  );
};

// Export Modal Component
const ExportModal = ({ isOpen, onClose, data, stats }) => {
  const [format, setFormat] = useState('newsletter');
  
  if (!isOpen) return null;

  const topItems = data.slice(0, 5);
  
  const newsletterText = `🔥 AI Hype Report - ${new Date().toLocaleDateString()}

📊 TODAY'S STATS:
• Total Items Tracked: ${stats?.total_items || 0}
• Viral Items: ${stats?.viral_count || 0}
• Hot Items: ${stats?.hot_count || 0}

🏆 TOP STORY: ${getTitle(topItems[0])}
${getDescription(topItems[0])}
🔗 ${topItems[0]?.url}

📈 RISING STARS:
${topItems.slice(1, 5).map((item, i) => `${i + 2}. ${getTitle(item)} (${getPlatform(item)}): ${getDescription(item).slice(0, 100)}...`).join('\n')}

#AI #TechNews #AIHypeTracker`;

  const youtubeScript = `🎬 AI HYPE TRACKER - Video Script

[INTRO]
What's up everyone! Here's your daily AI hype update for ${new Date().toLocaleDateString()}.

[MAIN STORY]
The biggest news today is ${getTitle(topItems[0])}.
${getDescription(topItems[0])}

[OTHER HIGHLIGHTS]
${topItems.slice(1, 4).map((item, i) => `Number ${i + 2}: ${getTitle(item)} - ${getDescription(item).slice(0, 80)}...`).join('\n\n')}

[OUTRO]
That's your AI hype update! Like and subscribe for daily AI news.`;

  const csvData = `Rank,Title,Source,Platform,Score,URL,Description
${data.slice(0, 20).map((item, i) => 
  `${i + 1},"${getTitle(item)}","${item.source}","${getPlatform(item)}",${item.virality_score},"${item.url}","${getDescription(item).replace(/"/g, '""').slice(0, 200)}"`
).join('\n')}`;

  const getContent = () => {
    switch(format) {
      case 'youtube': return youtubeScript;
      case 'csv': return csvData;
      default: return newsletterText;
    }
  };

  return (
    <div className="fixed inset-0 bg-black/80 backdrop-blur-sm z-50 flex items-center justify-center p-4">
      <div className="bg-slate-900 border border-slate-700 w-full max-w-2xl rounded-2xl shadow-2xl p-6">
        <div className="flex justify-between items-center mb-6">
          <h2 className="text-xl font-bold text-white flex items-center gap-2">
            <Zap className="w-5 h-5 text-yellow-400" />
            Content Creator Export
          </h2>
          <button onClick={onClose} className="text-slate-400 hover:text-white">
            <X className="w-6 h-6" />
          </button>
        </div>

        <div className="grid grid-cols-2 gap-4 mb-6">
          <div className="space-y-2">
            <label className="text-sm font-medium text-slate-300">Format</label>
            <div className="flex flex-col gap-2">
              {[
                { id: 'newsletter', name: 'Newsletter / Post' },
                { id: 'youtube', name: 'YouTube Script' },
                { id: 'csv', name: 'CSV Data' }
              ].map(f => (
                <button 
                  key={f.id}
                  onClick={() => setFormat(f.id)}
                  className={`flex items-center justify-between px-4 py-3 rounded-xl border transition-colors ${
                    format === f.id 
                      ? 'bg-indigo-600 text-white border-indigo-400' 
                      : 'bg-slate-800 text-slate-400 hover:text-slate-200 border-slate-700 hover:border-slate-600'
                  }`}
                >
                  <span className="font-medium">{f.name}</span>
                  {format === f.id && <span className="text-xs bg-indigo-500 px-2 py-0.5 rounded">Selected</span>}
                </button>
              ))}
            </div>
          </div>
          
          <div className="space-y-2">
            <label className="text-sm font-medium text-slate-300">Preview</label>
            <textarea 
              readOnly
              value={getContent()}
              className="w-full h-48 bg-slate-950 border border-slate-700 rounded-xl p-3 text-sm text-slate-300 font-mono resize-none focus:outline-none focus:border-indigo-500"
            />
          </div>
        </div>

        <div className="flex justify-end gap-3 pt-4 border-t border-slate-800">
          <button onClick={onClose} className="px-4 py-2 text-slate-400 hover:text-white">Cancel</button>
          <button 
            onClick={() => {
              navigator.clipboard.writeText(getContent());
              onClose();
            }}
            className="flex items-center gap-2 px-6 py-2 bg-white text-slate-900 font-bold rounded-lg hover:bg-slate-200 transition-colors"
          >
            <Copy className="w-4 h-4" />
            Copy to Clipboard
          </button>
        </div>
      </div>
    </div>
  );
};

// User Menu Component
const UserMenu = ({ user, onSignIn, onSignOut }) => {
  const [isOpen, setIsOpen] = useState(false);

  if (!user) {
    return (
      <button
        onClick={onSignIn}
        className="flex items-center gap-2 bg-white text-slate-900 px-4 py-2 rounded-lg text-sm font-medium hover:bg-slate-100 transition-colors"
      >
        <svg className="w-4 h-4" viewBox="0 0 24 24">
          <path fill="#4285F4" d="M22.56 12.25c0-.78-.07-1.53-.2-2.25H12v4.26h5.92c-.26 1.37-1.04 2.53-2.21 3.31v2.77h3.57c2.08-1.92 3.28-4.74 3.28-8.09z"/>
          <path fill="#34A853" d="M12 23c2.97 0 5.46-.98 7.28-2.66l-3.57-2.77c-.98.66-2.23 1.06-3.71 1.06-2.86 0-5.29-1.93-6.16-4.53H2.18v2.84C3.99 20.53 7.7 23 12 23z"/>
          <path fill="#FBBC05" d="M5.84 14.09c-.22-.66-.35-1.36-.35-2.09s.13-1.43.35-2.09V7.07H2.18C1.43 8.55 1 10.22 1 12s.43 3.45 1.18 4.93l2.85-2.22.81-.62z"/>
          <path fill="#EA4335" d="M12 5.38c1.62 0 3.06.56 4.21 1.64l3.15-3.15C17.45 2.09 14.97 1 12 1 7.7 1 3.99 3.47 2.18 7.07l3.66 2.84c.87-2.6 3.3-4.53 6.16-4.53z"/>
        </svg>
        Sign in with Google
      </button>
    );
  }

  return (
    <div className="relative">
      <button
        onClick={() => setIsOpen(!isOpen)}
        className="flex items-center gap-2 hover:opacity-80 transition-opacity"
      >
        {user.user_metadata?.avatar_url ? (
          <img 
            src={user.user_metadata.avatar_url} 
            alt={user.user_metadata?.full_name || 'User'} 
            className="w-8 h-8 rounded-full border-2 border-indigo-500"
          />
        ) : (
          <div className="w-8 h-8 rounded-full bg-gradient-to-r from-pink-500 to-orange-400 flex items-center justify-center">
            <User className="w-4 h-4 text-white" />
          </div>
        )}
      </button>

      {isOpen && (
        <>
          <div 
            className="fixed inset-0 z-40" 
            onClick={() => setIsOpen(false)}
          />
          <div className="absolute right-0 top-12 z-50 w-64 bg-slate-800 border border-slate-700 rounded-xl shadow-xl p-4">
            <div className="flex items-center gap-3 mb-4 pb-4 border-b border-slate-700">
              {user.user_metadata?.avatar_url ? (
                <img 
                  src={user.user_metadata.avatar_url} 
                  alt="" 
                  className="w-10 h-10 rounded-full"
                />
              ) : (
                <div className="w-10 h-10 rounded-full bg-gradient-to-r from-pink-500 to-orange-400" />
              )}
              <div className="flex-1 min-w-0">
                <p className="text-white font-medium truncate">
                  {user.user_metadata?.full_name || 'User'}
                </p>
                <p className="text-slate-400 text-xs truncate">
                  {user.email}
                </p>
              </div>
            </div>
            <button
              onClick={() => {
                onSignOut();
                setIsOpen(false);
              }}
              className="w-full flex items-center gap-2 px-3 py-2 text-red-400 hover:bg-slate-700 rounded-lg transition-colors text-sm"
            >
              <LogOut className="w-4 h-4" />
              Sign Out
            </button>
          </div>
        </>
      )}
    </div>
  );
};

// Trending Keywords
const TRENDING_KEYWORDS = ["#AutonomousAgents", "#LocalLLMs", "#LLM", "#OpenSource", "#RAG", "#Transformers", "#GPT", "#Mistral"];

// Main App Component
export default function App() {
  const [filter, setFilter] = useState('All');
  const [isExportOpen, setIsExportOpen] = useState(false);
  const [isLoading, setIsLoading] = useState(true);
  const [data, setData] = useState([]);
  const [stats, setStats] = useState({});
  const [searchQuery, setSearchQuery] = useState('');
  const [error, setError] = useState(null);
  const [user, setUser] = useState(null);
  const [authLoading, setAuthLoading] = useState(true);

  // API base URL (Flask backend)
  const API_URL = 'http://localhost:5000';

  // Auth state listener
  useEffect(() => {
    const { data: { subscription } } = onAuthStateChange((user, event) => {
      setUser(user);
      setAuthLoading(false);
    });

    return () => subscription.unsubscribe();
  }, []);

  // Handle Google Sign In
  const handleSignIn = async () => {
    try {
      await signInWithGoogle();
    } catch (error) {
      console.error('Sign in error:', error);
      alert('Failed to sign in. Please try again.');
    }
  };

  // Handle Sign Out
  const handleSignOut = async () => {
    try {
      await signOut();
      setUser(null);
    } catch (error) {
      console.error('Sign out error:', error);
    }
  };

  // Load data from API or JSON file
  const loadData = async () => {
    setIsLoading(true);
    setError(null);
    try {
      // First try to load from API
      let jsonData = null;
      let statsData = null;
      
      try {
        const apiResponse = await fetch(`${API_URL}/api/data`);
        if (apiResponse.ok) {
          const result = await apiResponse.json();
          jsonData = result.items;
          statsData = result.stats;
        }
      } catch (apiErr) {
        console.log('API not available, trying static file...');
      }
      
      // Fallback to static JSON file
      if (!jsonData) {
        const response = await fetch('/data/ranked_data.json');
        if (!response.ok) throw new Error('Data not found');
        jsonData = await response.json();
      }
      
      setData(jsonData);
      
      // Use API stats or calculate from data
      if (statsData) {
        setStats(statsData);
      } else {
        const viral = jsonData.filter(d => d.virality_class === 'viral').length;
        const hot = jsonData.filter(d => d.virality_class === 'hot').length;
        const trending = jsonData.filter(d => d.virality_class === 'trending').length;
        
        setStats({
          total_items: jsonData.length,
          viral_count: viral,
          hot_count: hot,
          trending_count: trending,
          avg_score: jsonData.length > 0 
            ? (jsonData.reduce((a, b) => a + (b.virality_score || 0), 0) / jsonData.length).toFixed(1)
            : 0
        });
      }
    } catch (err) {
      console.log('Loading sample data...');
      // Load sample data if file not found
      loadSampleData();
    }
    setIsLoading(false);
  };

  // Trigger a fresh scrape
  const triggerScrape = async () => {
    setIsLoading(true);
    try {
      const response = await fetch(`${API_URL}/api/scrape`);
      const result = await response.json();
      if (result.success) {
        setData(result.items);
        setStats(result.stats);
      }
    } catch (err) {
      console.error('Scrape failed:', err);
      alert('Could not trigger scrape. Make sure the backend server is running.');
    }
    setIsLoading(false);
  };

  // Sample data fallback
  const loadSampleData = () => {
    const sampleData = [
      {
        source: "github",
        full_name: "GibsonAI/Memori",
        name: "Memori",
        url: "https://github.com/GibsonAI/Memori",
        description: "Open-Source Memory Engine for LLMs, AI Agents & Multi-Agent Systems",
        language: "Python",
        stars: 7145,
        stars_today: 311,
        is_ai_related: true,
        virality_score: 1649,
        virality_class: "viral"
      },
      {
        source: "github",
        full_name: "Zie619/n8n-workflows",
        name: "n8n-workflows",
        url: "https://github.com/Zie619/n8n-workflows",
        description: "All of the workflows of n8n I could find (also from the site itself)",
        language: "Python",
        stars: 44420,
        stars_today: 248,
        is_ai_related: true,
        virality_score: 1324,
        virality_class: "viral"
      },
      {
        source: "github",
        full_name: "HKUDS/LightRAG",
        name: "LightRAG",
        url: "https://github.com/HKUDS/LightRAG",
        description: "Simple and Fast Retrieval-Augmented Generation",
        language: "Python",
        stars: 24479,
        stars_today: 124,
        is_ai_related: true,
        virality_score: 720,
        virality_class: "viral"
      },
      {
        source: "huggingface",
        model_id: "deepseek-ai/DeepSeek-R1",
        name: "DeepSeek-R1",
        url: "https://huggingface.co/deepseek-ai/DeepSeek-R1",
        model_type: "LLM",
        pipeline_tag: "text-generation",
        likes: 12900,
        downloads: 1020000,
        virality_score: 140,
        virality_class: "viral"
      },
      {
        source: "huggingface",
        model_id: "black-forest-labs/FLUX.1-dev",
        name: "FLUX.1-dev",
        url: "https://huggingface.co/black-forest-labs/FLUX.1-dev",
        model_type: "Image Generation",
        pipeline_tag: "text-to-image",
        likes: 11900,
        downloads: 1470000,
        virality_score: 135,
        virality_class: "viral"
      },
      {
        source: "news",
        title: "OpenAI announces new AI model capabilities",
        url: "https://techcrunch.com",
        news_source: "TechCrunch",
        summary: "OpenAI has unveiled new capabilities for its latest AI models, pushing the boundaries of what's possible.",
        entities: ["OpenAI", "GPT-4"],
        points: 500,
        virality_score: 69,
        virality_class: "trending"
      }
    ];
    
    setData(sampleData);
    setStats({
      total_items: sampleData.length,
      viral_count: 5,
      hot_count: 1,
      trending_count: 0,
      avg_score: 673
    });
  };

  useEffect(() => {
    loadData();
  }, []);

  // Filter and search data
  const filteredData = data.filter(item => {
    // Source filter
    const sourceMatch = filter === 'All' || item.source === filter.toLowerCase();
    
    // Search filter - search across multiple fields
    const query = searchQuery.toLowerCase().trim();
    const searchMatch = !query || 
      (getTitle(item) || '').toLowerCase().includes(query) ||
      (getDescription(item) || '').toLowerCase().includes(query) ||
      (item.full_name || '').toLowerCase().includes(query) ||
      (item.language || '').toLowerCase().includes(query) ||
      (item.model_id || '').toLowerCase().includes(query) ||
      (item.owner || '').toLowerCase().includes(query);
    
    return sourceMatch && searchMatch;
  });

  // Debug search
  useEffect(() => {
    console.log('Search query:', searchQuery, 'Data length:', data.length, 'Filtered:', filteredData.length);
  }, [searchQuery, data.length, filteredData.length]);

  // Get top items for stats
  const topGithub = data.find(d => d.source === 'github');
  const topHF = data.find(d => d.source === 'huggingface');
  const totalMentions = data.reduce((acc, item) => {
    return acc + (item.stars || 0) + (item.likes || 0) + (item.downloads || 0) / 1000;
  }, 0);

  return (
    <div className="min-h-screen bg-slate-950 text-slate-200 font-sans selection:bg-indigo-500/30">
      
      {/* Top Navigation */}
      <nav className="sticky top-0 z-40 bg-slate-950/80 backdrop-blur-md border-b border-slate-800 px-4 md:px-6 py-3">
        <div className="max-w-7xl mx-auto flex items-center justify-between">
          <div className="flex items-center gap-3">
            <div className="w-10 h-10 bg-gradient-to-br from-indigo-500 to-purple-600 rounded-xl flex items-center justify-center shadow-lg shadow-indigo-500/20">
              <TrendingUp className="text-white w-6 h-6" />
            </div>
            <div>
              <h1 className="text-xl font-bold text-white leading-none tracking-tight">AI Hype Tracker</h1>
              <p className="text-xs text-slate-400 font-medium tracking-wide">DAILY VIRALITY DASHBOARD</p>
            </div>
          </div>

          <div className="hidden md:flex items-center gap-4">
            <div className="relative">
              <Search className="absolute left-3 top-1/2 -translate-y-1/2 w-4 h-4 text-slate-500" />
              <input 
                type="text" 
                placeholder="Search trends..." 
                value={searchQuery}
                onChange={(e) => setSearchQuery(e.target.value)}
                className="bg-slate-900 border border-slate-800 rounded-full py-1.5 pl-9 pr-4 text-sm focus:outline-none focus:border-indigo-500 focus:ring-1 focus:ring-indigo-500 w-64 transition-all"
              />
            </div>
            <button 
              onClick={() => setIsExportOpen(true)}
              className="flex items-center gap-2 bg-slate-800 hover:bg-slate-700 text-white px-4 py-2 rounded-lg text-sm font-medium transition-colors border border-slate-700"
            >
              <Download className="w-4 h-4" />
              Export Report
            </button>
            <UserMenu user={user} onSignIn={handleSignIn} onSignOut={handleSignOut} />
          </div>
          
          <button className="md:hidden text-slate-400">
            <Menu className="w-6 h-6" />
          </button>
        </div>
      </nav>

      {/* Mobile Search Bar */}
      <div className="md:hidden max-w-7xl mx-auto px-4 py-3">
        <div className="relative">
          <Search className="absolute left-3 top-1/2 -translate-y-1/2 w-4 h-4 text-slate-500" />
          <input 
            type="text" 
            placeholder="Search trends..." 
            value={searchQuery}
            onChange={(e) => setSearchQuery(e.target.value)}
            className="w-full bg-slate-900 border border-slate-800 rounded-full py-2 pl-9 pr-4 text-sm focus:outline-none focus:border-indigo-500 focus:ring-1 focus:ring-indigo-500 transition-all"
          />
        </div>
      </div>

      <div className="max-w-7xl mx-auto p-4 md:p-6 grid grid-cols-1 lg:grid-cols-12 gap-6">
        
        {/* Left Sidebar - Filters & Trends */}
        <div className="lg:col-span-3 space-y-6">
          <div className="bg-slate-900 border border-slate-800 rounded-2xl p-4">
            <div className="flex items-center justify-between mb-4">
              <h2 className="font-bold text-white text-sm uppercase tracking-wider">Sources</h2>
              <Filter className="w-4 h-4 text-slate-500" />
            </div>
            
            <nav className="space-y-1">
              {[
                { name: 'All Sources', icon: Globe, id: 'All', color: 'text-indigo-400' },
                { name: 'GitHub Repos', icon: Github, id: 'github', color: 'text-gray-200' },
                { name: 'Hugging Face', icon: Brain, id: 'huggingface', color: 'text-yellow-400' },
                { name: 'AI News', icon: Newspaper, id: 'news', color: 'text-blue-400' },
              ].map((item) => (
                <button
                  key={item.id}
                  onClick={() => setFilter(item.id)}
                  className={`w-full flex items-center gap-3 px-3 py-2.5 rounded-lg text-sm font-medium transition-all ${
                    filter === item.id
                      ? 'bg-indigo-500/10 text-indigo-300 border border-indigo-500/20' 
                      : 'text-slate-400 hover:bg-slate-800 hover:text-slate-200'
                  }`}
                >
                  <item.icon className={`w-4 h-4 ${item.color}`} />
                  {item.name}
                </button>
              ))}
            </nav>
          </div>

          <div className="bg-slate-900 border border-slate-800 rounded-2xl p-4">
            <h2 className="font-bold text-white text-sm uppercase tracking-wider mb-4">Trending Keywords</h2>
            <div className="flex flex-wrap gap-2">
              {TRENDING_KEYWORDS.map(tag => (
                <span 
                  key={tag} 
                  onClick={() => setSearchQuery(tag.replace('#', ''))}
                  className="text-xs bg-slate-800 text-slate-300 px-3 py-1.5 rounded-full border border-slate-700 hover:border-slate-500 cursor-pointer transition-colors"
                >
                  {tag}
                </span>
              ))}
            </div>
          </div>

          <div className="bg-gradient-to-br from-indigo-900/50 to-purple-900/50 border border-indigo-500/30 rounded-2xl p-6 text-center">
            <h3 className="text-white font-bold mb-2">Pro Scraper</h3>
            <p className="text-xs text-indigo-200 mb-4">Get hourly updates and API access for your automated pipelines.</p>
            <button className="w-full bg-indigo-500 hover:bg-indigo-600 text-white py-2 rounded-lg text-sm font-medium transition-colors">
              Upgrade
            </button>
          </div>
        </div>

        {/* Main Feed */}
        <div className="lg:col-span-9">
          
          {/* Action Bar */}
          <div className="flex items-center justify-between mb-6">
            <div>
              <h2 className="text-2xl font-bold text-white">Top Hype Today</h2>
              <p className="text-slate-400 text-sm">Ranked by virality score across the web</p>
            </div>
            
            <button 
              onClick={loadData}
              className={`flex items-center gap-2 px-4 py-2 bg-slate-800 hover:bg-slate-700 text-slate-200 rounded-lg text-sm font-medium border border-slate-700 transition-all ${isLoading ? 'animate-pulse' : ''}`}
            >
              <RefreshCw className={`w-4 h-4 ${isLoading ? 'animate-spin' : ''}`} />
              {isLoading ? 'Loading...' : 'Refresh'}
            </button>
            <button 
              onClick={triggerScrape}
              disabled={isLoading}
              className="flex items-center gap-2 px-4 py-2 bg-indigo-600 hover:bg-indigo-500 text-white rounded-lg text-sm font-medium transition-all disabled:opacity-50 disabled:cursor-not-allowed"
            >
              <Zap className="w-4 h-4" />
              Scrape Now
            </button>
          </div>

          {/* Stats Cards */}
          <div className="grid grid-cols-1 md:grid-cols-3 gap-4 mb-8">
            <div className="bg-slate-900 border border-slate-800 p-4 rounded-xl flex items-center gap-4">
              <div className="w-12 h-12 rounded-full bg-emerald-500/10 flex items-center justify-center text-emerald-400">
                <Github className="w-6 h-6" />
              </div>
              <div>
                <p className="text-xs text-slate-500 font-medium uppercase">Top Repo</p>
                <p className="text-lg font-bold text-white truncate">{topGithub?.name || 'Loading...'}</p>
              </div>
            </div>
            <div className="bg-slate-900 border border-slate-800 p-4 rounded-xl flex items-center gap-4">
              <div className="w-12 h-12 rounded-full bg-yellow-500/10 flex items-center justify-center text-yellow-400">
                <Brain className="w-6 h-6" />
              </div>
              <div>
                <p className="text-xs text-slate-500 font-medium uppercase">Top Model</p>
                <p className="text-lg font-bold text-white truncate">{topHF?.name || topHF?.model_id?.split('/')[1] || 'Loading...'}</p>
              </div>
            </div>
            <div className="bg-slate-900 border border-slate-800 p-4 rounded-xl flex items-center gap-4">
              <div className="w-12 h-12 rounded-full bg-blue-500/10 flex items-center justify-center text-blue-400">
                <BarChart3 className="w-6 h-6" />
              </div>
              <div>
                <p className="text-xs text-slate-500 font-medium uppercase">Items Tracked</p>
                <p className="text-lg font-bold text-white">{stats.total_items || 0}</p>
              </div>
            </div>
          </div>

          {/* Virality Stats Bar */}
          <div className="flex gap-4 mb-6 p-4 bg-slate-900/50 border border-slate-800 rounded-xl">
            <div className="flex items-center gap-2">
              <span className="w-3 h-3 rounded-full bg-rose-500"></span>
              <span className="text-sm text-slate-400">Viral: <span className="text-white font-bold">{stats.viral_count || 0}</span></span>
            </div>
            <div className="flex items-center gap-2">
              <span className="w-3 h-3 rounded-full bg-orange-500"></span>
              <span className="text-sm text-slate-400">Hot: <span className="text-white font-bold">{stats.hot_count || 0}</span></span>
            </div>
            <div className="flex items-center gap-2">
              <span className="w-3 h-3 rounded-full bg-yellow-500"></span>
              <span className="text-sm text-slate-400">Trending: <span className="text-white font-bold">{stats.trending_count || 0}</span></span>
            </div>
            <div className="ml-auto text-sm text-slate-400">
              Avg Score: <span className="text-indigo-400 font-bold">{stats.avg_score || 0}</span>
            </div>
          </div>

          {/* List View */}
          <div className="space-y-4">
            {isLoading ? (
              // Skeleton Loading State
              [1,2,3,4,5].map(i => (
                <div key={i} className="h-32 bg-slate-900 rounded-xl animate-pulse"></div>
              ))
            ) : (
              filteredData.slice(0, 20).map((item, index) => (
                <Card key={item.id || index} item={item} rank={index + 1} />
              ))
            )}
            
            {!isLoading && filteredData.length === 0 && (
              <div className="text-center py-20 text-slate-500">
                <Search className="w-12 h-12 mx-auto mb-4 opacity-50" />
                <p>No hype found for this category.</p>
              </div>
            )}
          </div>
          
          {filteredData.length > 20 && (
            <div className="mt-8 flex justify-center">
              <button className="text-slate-500 hover:text-indigo-400 text-sm font-medium transition-colors">
                Load More ({filteredData.length - 20} more items)
              </button>
            </div>
          )}
        </div>
      </div>

      {/* Footer */}
      <footer className="border-t border-slate-800 mt-12 py-8">
        <div className="max-w-7xl mx-auto px-4 text-center text-slate-500 text-sm">
          <p>AI Hype Tracker • Perfect for newsletters, YouTube content, and Medium posts 📝</p>
          <p className="mt-2">Data refreshed daily from GitHub, Hugging Face, and AI news sources</p>
        </div>
      </footer>

      <ExportModal 
        isOpen={isExportOpen} 
        onClose={() => setIsExportOpen(false)} 
        data={filteredData}
        stats={stats}
      />
    </div>
  );
}
