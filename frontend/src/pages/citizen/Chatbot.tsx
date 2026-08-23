import React, { useState, useEffect, useRef } from "react";
import { useNavigate } from "react-router-dom";
import { sendMessage, sendVoiceQuery, getSpeechSynthesis } from "../../api/chatbot";
import { useAuth } from "../../context/AuthContext";
import { motion, AnimatePresence } from "framer-motion";
import {
  Send,
  MapPin,
  Paperclip,
  Mic,
  Loader2,
  CheckCircle2,
  ArrowRight,
  RefreshCw,
  Home
} from "lucide-react";
import Button from "../../components/ui/Button";
import Card from "../../components/ui/Card";
import Toast from "../../components/ui/Toast";

interface Message {
  id: string;
  sender: "user" | "ai";
  text: string;
  timestamp: Date;
  isConfirmation?: boolean;
}

export const ChatbotPage: React.FC = () => {
  const navigate = useNavigate();
  const { user } = useAuth();
  const [sessionId, setSessionId] = useState<string>("");
  const [messages, setMessages] = useState<Message[]>([]);
  const [input, setInput] = useState("");
  const [loading, setLoading] = useState(false);
  const [successComplaintId, setSuccessComplaintId] = useState<string | null>(null);

  // Audio recording states
  const [recording, setRecording] = useState(false);
  const [mediaRecorder, setMediaRecorder] = useState<MediaRecorder | null>(null);

  const [toastMsg, setToastMsg] = useState("");
  const [toastOpen, setToastOpen] = useState(false);

  const messagesEndRef = useRef<HTMLDivElement>(null);

  // Generate session ID on mount and send initial message
  useEffect(() => {
    const sessionUuid = Math.random().toString(36).substring(2, 15);
    setSessionId(sessionUuid);
    
    setMessages([
      {
        id: "init",
        sender: "ai",
        text: "Hello! I am your AI Citizen Assistant. 🏛️\n\nI can help you report civic issues (like potholes, garbage piles, broken lights, sewage overflow) or track your complaint status.\n\nWhat issue would you like to report today?",
        timestamp: new Date()
      }
    ]);
  }, []);

  const scrollToBottom = () => {
    messagesEndRef.current?.scrollIntoView({ behavior: "smooth" });
  };

  useEffect(() => {
    scrollToBottom();
  }, [messages, loading]);

  const handleSend = async (textToSend: string) => {
    if (!textToSend.trim()) return;

    // Append User message
    const userMsg: Message = {
      id: Math.random().toString(36).substring(2, 9),
      sender: "user",
      text: textToSend,
      timestamp: new Date()
    };
    setMessages(prev => [...prev, userMsg]);
    setInput("");
    setLoading(true);

    try {
      const activeLang = user?.preferred_language || "en";
      const res = await sendMessage({
        session_id: sessionId,
        message: textToSend,
        language: activeLang
      });

      if (res.success) {
        const aiResponse = res.data;
        
        // Append AI response
        const aiMsg: Message = {
          id: Math.random().toString(36).substring(2, 9),
          sender: "ai",
          text: aiResponse.message,
          timestamp: new Date()
        };
        setMessages(prev => [...prev, aiMsg]);

        // Synthesize response speech back
        playSpeech(aiResponse.message, activeLang);

        // Check if complaint submitted successfully
        const matchId = aiResponse.message.match(/CIV-\d{4}-\d{6}/);
        if (matchId && aiResponse.intent === "SUBMIT_COMPLAINT") {
          setSuccessComplaintId(matchId[0]);
        }
      }
    } catch (err: any) {
      setToastMsg(err.message || "Failed to communicate with AI.");
      setToastOpen(true);
    } finally {
      setLoading(false);
    }
  };

  const handleSuggestClick = (suggestion: string) => {
    handleSend(suggestion);
  };

  const handleAttachLocation = () => {
    if (navigator.geolocation) {
      navigator.geolocation.getCurrentPosition(
        (position) => {
          const { latitude, longitude } = position.coords;
          handleSend(`${latitude.toFixed(6)}, ${longitude.toFixed(6)}`);
        },
        (error) => {
          // Fallback Coimbatore coordinates for demo
          handleSend("11.0168, 76.9558");
          setToastMsg("Could not fetch geolocation. Using default coordinates.");
          setToastOpen(true);
        }
      );
    } else {
      setToastMsg("Geolocation is not supported by your browser.");
      setToastOpen(true);
    }
  };

  // Audio synthesizer player helper
  const playSpeech = async (text: string, lang: string) => {
    try {
      const audioBlob = await getSpeechSynthesis(text, lang);
      const audioUrl = URL.createObjectURL(audioBlob);
      const audio = new Audio(audioUrl);
      audio.play();
    } catch (err) {
      console.error("Text-to-Speech failed:", err);
    }
  };

  // Audio recording helpers
  const startRecording = async () => {
    try {
      const stream = await navigator.mediaDevices.getUserMedia({ audio: true });
      const recorder = new MediaRecorder(stream);
      const chunks: Blob[] = [];
      
      recorder.ondataavailable = (e) => {
        if (e.data.size > 0) chunks.push(e.data);
      };
      
      recorder.onstop = async () => {
        const audioBlob = new Blob(chunks, { type: "audio/wav" });
        await handleVoiceUpload(audioBlob);
        stream.getTracks().forEach(t => t.stop());
      };
      
      recorder.start();
      setMediaRecorder(recorder);
      setRecording(true);
    } catch (err) {
      setToastMsg("Microphone access denied or not supported by this browser.");
      setToastOpen(true);
    }
  };

  const stopRecording = () => {
    if (mediaRecorder && recording) {
      mediaRecorder.stop();
      setRecording(false);
    }
  };

  const handleVoiceUpload = async (audioBlob: Blob) => {
    setLoading(true);
    try {
      const activeLang = user?.preferred_language || "en";
      const res = await sendVoiceQuery(audioBlob, sessionId, activeLang);
      if (res.success) {
        // Render user transcript
        const userMsg: Message = {
          id: Math.random().toString(36).substring(2, 9),
          sender: "user",
          text: `🎙️ ${res.data.transcript}`,
          timestamp: new Date()
        };
        setMessages(prev => [...prev, userMsg]);

        // Render AI Response
        const aiMsg: Message = {
          id: Math.random().toString(36).substring(2, 9),
          sender: "ai",
          text: res.data.response,
          timestamp: new Date()
        };
        setMessages(prev => [...prev, aiMsg]);

        // Play synthesized response back
        playSpeech(res.data.response, activeLang);

        const matchId = res.data.response.match(/CIV-\d{4}-\d{6}/);
        if (matchId && res.data.intent === "SUBMIT_COMPLAINT") {
          setSuccessComplaintId(matchId[0]);
        }
      }
    } catch (err: any) {
      setToastMsg(err.message || "Failed to process voice query.");
      setToastOpen(true);
    } finally {
      setLoading(false);
    }
  };

  // Mock image upload link
  const handleAttachPhoto = () => {
    // Generate a random image URL for demo attachments
    const mockImageUrls = [
      "https://images.unsplash.com/photo-1515162305285-0293e4767cc2?w=800", // Pothole
      "https://images.unsplash.com/photo-1611284446314-60a58ac0deb9?w=800", // Garbage
      "https://images.unsplash.com/photo-1509395062183-67c5ad6faff9?w=800", // Street light
    ];
    const randomUrl = mockImageUrls[Math.floor(Math.random() * mockImageUrls.length)];
    handleSend(randomUrl);
  };

  const suggestions = [
    "Report garbage dumped near my street",
    "There is a deep pothole in Gandhipuram",
    "Street light is not working near Ward 14",
    "Track complaint CIV-2026-000421"
  ];

  // Render Success Screen if complaint submitted successfully
  if (successComplaintId) {
    return (
      <div className="max-w-md mx-auto py-12 text-center font-sans text-brand-textPrimary space-y-6">
        <motion.div
          initial={{ scale: 0.8, opacity: 0 }}
          animate={{ scale: 1, opacity: 1 }}
          transition={{ type: "spring", duration: 0.5 }}
          className="h-20 w-20 rounded-full bg-green-100 text-brand-success flex items-center justify-center mx-auto"
        >
          <CheckCircle2 size={48} />
        </motion.div>

        <div className="space-y-2">
          <h1 className="text-2xl font-bold">Complaint Submitted Successfully</h1>
          <p className="text-sm text-brand-textSecondary">
            Your ticket has been registered in the municipal database.
          </p>
        </div>

        <Card className="bg-white border border-brand-border p-6 shadow-md text-left space-y-3">
          <p className="text-xs uppercase font-bold text-brand-textMuted tracking-wider">Complaint Reference</p>
          <h2 className="text-2xl font-mono font-bold text-brand-primary tracking-tight">{successComplaintId}</h2>
          <div className="h-px bg-brand-border my-2" />
          <p className="text-xs text-brand-textSecondary">
            📋 <strong>Next Step</strong>: Our administrators will verify details and assign a field officer.
          </p>
        </Card>

        <div className="flex flex-col sm:flex-row gap-3 justify-center">
          <Button size="md" onClick={() => navigate(`/citizen/complaints/${successComplaintId}`)}>
            Track Complaint
          </Button>
          <Button size="md" variant="secondary" onClick={() => navigate("/citizen")}>
            Back to Dashboard
          </Button>
        </div>
      </div>
    );
  }

  return (
    <div className="h-[80vh] flex flex-col bg-white rounded-2xl border border-brand-border shadow-md overflow-hidden font-sans text-left">
      {/* Chat Header */}
      <div className="bg-white border-b border-brand-border px-6 py-4 flex items-center justify-between">
        <div className="flex items-center gap-3">
          <div className="h-10 w-10 rounded-full bg-brand-primaryLight text-brand-primary font-bold flex items-center justify-center border border-blue-200">
            🤖
          </div>
          <div>
            <h3 className="font-bold text-sm text-brand-textPrimary">AI Citizen Assistant</h3>
            <p className="text-xs text-brand-success font-medium flex items-center gap-1">
              <span className="h-1.5 w-1.5 rounded-full bg-brand-success animate-pulse" /> Online • Ready to help
            </p>
          </div>
        </div>

        <Button
          size="sm"
          variant="secondary"
          className="text-xs flex items-center gap-1"
          onClick={() => window.location.reload()}
        >
          <RefreshCw size={12} /> Restart Session
        </Button>
      </div>

      {/* Chat Messages Log */}
      <div className="flex-1 overflow-y-auto p-6 space-y-4 bg-slate-50/50">
        <AnimatePresence initial={false}>
          {messages.map((msg) => {
            const isAi = msg.sender === "ai";
            return (
              <motion.div
                key={msg.id}
                initial={{ opacity: 0, y: 10 }}
                animate={{ opacity: 1, y: 0 }}
                className={`flex items-start gap-2.5 ${isAi ? "" : "justify-end"}`}
              >
                {isAi && (
                  <div className="h-8 w-8 shrink-0 rounded-full bg-brand-primaryLight text-brand-primary font-bold flex items-center justify-center text-xs border border-blue-200">
                    🤖
                  </div>
                )}
                
                <div
                  className={`px-4 py-3 rounded-2xl max-w-[80%] text-sm shadow-sm whitespace-pre-wrap ${
                    isAi
                      ? "bg-white text-brand-textPrimary border border-brand-border rounded-tl-none"
                      : "bg-brand-primary text-white rounded-tr-none"
                  }`}
                >
                  {/* Process formatted/preview blocks slightly cleaner if needed */}
                  {msg.text}
                </div>

                {!isAi && (
                  <div className="h-8 w-8 shrink-0 rounded-full bg-blue-100 text-brand-primary font-bold flex items-center justify-center text-xs border border-blue-200">
                    U
                  </div>
                )}
              </motion.div>
            );
          })}
        </AnimatePresence>
        
        {loading && (
          <div className="flex items-start gap-2.5">
            <div className="h-8 w-8 rounded-full bg-brand-primaryLight text-brand-primary font-bold flex items-center justify-center text-xs border border-blue-200">
              🤖
            </div>
            <div className="bg-white text-brand-textSecondary border border-brand-border px-4 py-3 rounded-2xl rounded-tl-none shadow-sm flex items-center gap-1">
              <Loader2 className="animate-spin text-brand-primary" size={16} />
              <span className="text-xs font-medium">Assistant is thinking...</span>
            </div>
          </div>
        )}
        <div ref={messagesEndRef} />
      </div>

      {/* Suggested Questions List (shows only at start) */}
      {messages.length === 1 && !loading && (
        <div className="px-6 py-3 border-t border-brand-border flex items-center gap-2 overflow-x-auto whitespace-nowrap bg-white">
          <span className="text-xs text-brand-textMuted font-medium">Try asking:</span>
          {suggestions.map((sug, i) => (
            <button
              key={i}
              onClick={() => handleSuggestClick(sug)}
              className="text-xs border border-brand-border bg-white text-brand-textSecondary px-3 py-1.5 rounded-lg hover:border-brand-primary hover:text-brand-primary transition-all shrink-0"
            >
              {sug}
            </button>
          ))}
        </div>
      )}

      {/* Chat Input Bar */}
      <div className="bg-white border-t border-brand-border p-4 flex flex-col sm:flex-row gap-2">
        <div className="flex items-center gap-2 w-full sm:w-auto shrink-0 justify-start pb-2 sm:pb-0">
          <button
            onClick={handleAttachLocation}
            title="Attach Current Location"
            className="p-2.5 rounded-lg border border-brand-border text-brand-textSecondary hover:bg-brand-bg hover:text-brand-primary transition-colors"
          >
            <MapPin size={18} />
          </button>
          <button
            onClick={handleAttachPhoto}
            title="Attach Image Evidence"
            className="p-2.5 rounded-lg border border-brand-border text-brand-textSecondary hover:bg-brand-bg hover:text-brand-primary transition-colors"
          >
            <Paperclip size={18} />
          </button>
          <button
            onClick={recording ? stopRecording : startRecording}
            title={recording ? "Stop Recording" : "Voice Input (Speech)"}
            className={`p-2.5 rounded-lg border transition-all ${
              recording
                ? "bg-red-500 border-red-500 text-white animate-pulse"
                : "border-brand-border text-brand-textSecondary hover:bg-brand-bg hover:text-brand-primary"
            }`}
          >
            <Mic size={18} />
          </button>
        </div>

        <form
          onSubmit={(e) => {
            e.preventDefault();
            handleSend(input);
          }}
          className="flex-1 flex gap-2"
        >
          <input
            type="text"
            placeholder="Describe the problem, type 'yes' to confirm, or 'cancel' to discard..."
            value={input}
            onChange={(e) => setInput(e.target.value)}
            disabled={loading}
            className="flex-1 px-4 py-2.5 rounded-lg border border-brand-border bg-brand-bg text-brand-textPrimary text-sm focus:outline-none focus:border-brand-primary focus:ring-1 focus:ring-brand-primary disabled:opacity-50"
          />
          <Button type="submit" disabled={!input.trim() || loading}>
            <Send size={16} />
          </Button>
        </form>
      </div>

      <Toast
        message={toastMsg}
        type="error"
        isOpen={toastOpen}
        onClose={() => setToastOpen(false)}
      />
    </div>
  );
};
export default ChatbotPage;
