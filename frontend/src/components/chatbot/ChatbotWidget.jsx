import { useState, useRef, useEffect } from "react";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { ScrollArea } from "@/components/ui/scroll-area";
import {
  DropdownMenu,
  DropdownMenuContent,
  DropdownMenuItem,
  DropdownMenuTrigger,
  DropdownMenuSeparator,
  DropdownMenuLabel,
} from "@/components/ui/dropdown-menu";
import { useChatbot } from "@/hooks/useChatbot";
import { useVoiceInput, SUPPORTED_LANGUAGES } from "@/hooks/useVoiceInput";
import { useChatbotAccessibility } from "@/hooks/useChatbotAccessibility";
import {
  MessageCircle,
  X,
  Send,
  Bot,
  User,
  Stethoscope,
  Calendar,
  HelpCircle,
  Clock,
  Mic,
  MicOff,
  Languages,
  Image,
  AlertTriangle,
  Phone,
  RefreshCw,
  Settings,
  Type,
  Contrast,
  Loader2,
} from "lucide-react";
import { cn } from "@/lib/utils";
import { useNavigate } from "react-router-dom";

const suggestedQuestions = [
  {
    icon: HelpCircle,
    text: "I have a headache and fever",
    label: "Check symptoms",
  },
  {
    icon: Calendar,
    text: "I want to book an appointment with a cardiologist",
    label: "Book appointment",
  },
  {
    icon: Clock,
    text: "What should I bring to my appointment?",
    label: "Appointment tips",
  },
  {
    icon: Stethoscope,
    text: "What's my current queue position?",
    label: "Queue status",
  },
];

const EMERGENCY_NUMBER = "108"; // India ambulance number

export function ChatbotWidget({ patientId }) {
  const navigate = useNavigate();
  const [isOpen, setIsOpen] = useState(false);
  const [input, setInput] = useState("");
  const [voiceLanguage, setVoiceLanguage] = useState("en-IN");
  const [selectedImage, setSelectedImage] = useState(null);
  const [imagePreview, setImagePreview] = useState(null);

  const { messages, isLoading, sendMessage, clearMessages, retryMessage } =
    useChatbot(patientId);
  const {
    fontSize,
    contrastMode,
    cycleFontSize,
    toggleContrastMode,
    fontSizeClass,
  } = useChatbotAccessibility();

  const scrollRef = useRef(null);
  const inputRef = useRef(null);
  const fileInputRef = useRef(null);

  const {
    isListening,
    isSupported,
    interimTranscript,
    toggleListening,
    changeLanguage,
  } = useVoiceInput({
    language: voiceLanguage,
    onResult: (transcript) => {
      setInput((prev) => prev + transcript + " ");
    },
    onError: (error) => {
      console.error("Voice error:", error);
    },
  });

  // Sync language changes
  useEffect(() => {
    changeLanguage(voiceLanguage);
  }, [voiceLanguage, changeLanguage]);

  useEffect(() => {
    if (scrollRef.current) {
      scrollRef.current.scrollTop = scrollRef.current.scrollHeight;
    }
  }, [messages]);

  useEffect(() => {
    if (isOpen && inputRef.current) {
      inputRef.current.focus();
    }
  }, [isOpen]);

  // Clear messages when chat is closed
  const handleClose = () => {
    setIsOpen(false);
    clearMessages();
    setSelectedImage(null);
    setImagePreview(null);
  };

  const handleSubmit = (e) => {
    e.preventDefault();
    if ((!input.trim() && !selectedImage) || isLoading) return;

    sendMessage(
      input.trim() || "Please analyze this image",
      selectedImage || undefined
    );
    setInput("");
    setSelectedImage(null);
    setImagePreview(null);
  };

  const handleSuggestedQuestion = (question) => {
    sendMessage(question);
  };

  const handleImageSelect = (e) => {
    const file = e.target.files?.[0];
    if (file) {
      if (file.size > 10 * 1024 * 1024) {
        alert("Image size should be less than 10MB");
        return;
      }

      const reader = new FileReader();
      reader.onload = (event) => {
        const base64 = event.target?.result;
        setSelectedImage(base64);
        setImagePreview(base64);
      };
      reader.readAsDataURL(file);
    }

    // Reset file input
    if (fileInputRef.current) {
      fileInputRef.current.value = "";
    }
  };

  const handleRemoveImage = () => {
    setSelectedImage(null);
    setImagePreview(null);
  };

  const handleEmergency = () => {
    window.location.href = `tel:${EMERGENCY_NUMBER}`;
  };

  const handleAction = (action) => {
    switch (action.action) {
      case "book_appointment":
        navigate("/appointments");
        handleClose();
        break;
      case "view_queue":
        navigate("/");
        handleClose();
        break;
      case "call_doctor":
        if (action.data?.phone) {
          window.location.href = `tel:${action.data.phone}`;
        }
        break;
      default:
        // Send new message
        sendMessage(action.label);
    }
  };

  const handleKeyDown = (e) => {
    // Keyboard navigation support
    if (e.key === "Escape") {
      handleClose();
    }
  };

  const renderMessage = (message, index) => {
    const isUser = message.role === "user";
    return (
      <div
        key={message.id || index}
        className={cn(
          "flex gap-3 mb-4",
          isUser ? "flex-row-reverse" : "flex-row"
        )}
      >
        <div
          className={cn(
            "flex-shrink-0 w-8 h-8 rounded-full flex items-center justify-center",
            isUser ? "bg-primary" : "bg-accent",
            contrastMode === "high" && "border-2 border-foreground"
          )}
        >
          {isUser ? (
            <User className="w-4 h-4 text-primary-foreground" />
          ) : (
            <Bot className="w-4 h-4 text-accent-foreground" />
          )}
        </div>
        <div className={cn("max-w-[80%] space-y-2", isUser && "text-right")}>
          {message.imageUrl && (
            <div
              className={cn(
                "rounded-lg overflow-hidden border",
                contrastMode === "high" ? "border-foreground" : "border-border"
              )}
            >
              <img
                src={message.imageUrl}
                alt="Uploaded medical image"
                className="max-w-full max-h-32 object-cover"
              />
            </div>
          )}
          <div
            className={cn(
              "rounded-2xl px-4 py-2",
              fontSizeClass,
              isUser
                ? cn(
                    "bg-primary text-primary-foreground rounded-br-sm",
                    message.error && "bg-destructive"
                  )
                : cn(
                    "bg-muted text-foreground rounded-bl-sm",
                    contrastMode === "high" &&
                      "bg-foreground/10 border border-foreground"
                  )
            )}
          >
            <p className="whitespace-pre-wrap">{message.content}</p>
          </div>
          {/* Error retry button */}
          {message.error && (
            <Button
              variant="ghost"
              size="sm"
              onClick={() => retryMessage(index)}
              className="gap-1 text-destructive hover:text-destructive"
            >
              <RefreshCw className="w-3 h-3" />
              Retry
            </Button>
          )}
          {/* Quick action buttons */}
          {message.actions && message.actions.length > 0 && (
            <div className="flex flex-wrap gap-2 mt-2">
              {message.actions.map((action, i) => (
                <Button
                  key={i}
                  variant="outline"
                  size="sm"
                  onClick={() => handleAction(action)}
                  className={cn(
                    "text-xs",
                    contrastMode === "high" && "border-2 border-foreground"
                  )}
                >
                  {action.label}
                </Button>
              ))}
            </div>
          )}
        </div>
      </div>
    );
  };

  const fontSizeLabel = {
    small: "A",
    medium: "A",
    large: "A",
    xlarge: "A",
  };

  return (
    <>
      {/* Hidden file input */}
      <input
        type="file"
        ref={fileInputRef}
        accept="image/*"
        onChange={handleImageSelect}
        className="hidden"
        aria-label="Upload medical image"
      />

      {/* Chat Button */}
      <Button
        onClick={() => setIsOpen(true)}
        className={cn(
          "fixed bottom-6 right-6 w-14 h-14 rounded-full shadow-lg z-50 transition-all duration-300",
          isOpen ? "scale-0 opacity-0" : "scale-100 opacity-100"
        )}
        variant="hero"
        size="icon"
        aria-label="Open chat"
      >
        <MessageCircle className="w-6 h-6" />
      </Button>

      {/* Emergency Button */}
      <Button
        onClick={handleEmergency}
        className={cn(
          "fixed bottom-6 right-24 w-14 h-14 rounded-full shadow-lg z-50 transition-all duration-300 bg-destructive hover:bg-destructive/90",
          isOpen ? "scale-0 opacity-0" : "scale-100 opacity-100"
        )}
        size="icon"
        aria-label="Emergency call"
        title="Call Emergency (108)"
      >
        <Phone className="w-6 h-6" />
      </Button>

      {/* Chat Window */}
      <div
        role="dialog"
        aria-modal="true"
        aria-labelledby="chatbot-title"
        onKeyDown={handleKeyDown}
        className={cn(
          "fixed bottom-6 right-6 z-50 transition-all duration-300 origin-bottom-right",
          isOpen
            ? "scale-100 opacity-100"
            : "scale-95 opacity-0 pointer-events-none"
        )}
      >
        <Card
          className={cn(
            "w-[380px] h-[600px] flex flex-col shadow-2xl border-primary/20",
            contrastMode === "high" &&
              "border-2 border-foreground bg-background"
          )}
        >
          {/* Header */}
          <CardHeader className="flex-shrink-0 pb-3 border-b">
            <div className="flex items-center justify-between">
              <div className="flex items-center gap-3">
                <div
                  className={cn(
                    "w-10 h-10 rounded-full bg-gradient-primary flex items-center justify-center",
                    contrastMode === "high" && "bg-primary"
                  )}
                >
                  <Bot className="w-5 h-5 text-primary-foreground" />
                </div>
                <div>
                  <CardTitle
                    id="chatbot-title"
                    className={cn("text-lg", fontSizeClass)}
                  >
                    MediAI Assistant
                  </CardTitle>
                  <p
                    className={cn(
                      "text-xs text-muted-foreground",
                      fontSizeClass
                    )}
                  >
                    Symptoms • Booking • Q&A
                  </p>
                </div>
              </div>
              <div className="flex items-center gap-1">
                {/* Settings dropdown */}
                <DropdownMenu>
                  <DropdownMenuTrigger asChild>
                    <Button
                      variant="ghost"
                      size="icon"
                      className="h-8 w-8"
                      aria-label="Accessibility settings"
                    >
                      <Settings className="w-4 h-4" />
                    </Button>
                  </DropdownMenuTrigger>
                  <DropdownMenuContent align="end">
                    <DropdownMenuLabel>Accessibility</DropdownMenuLabel>
                    <DropdownMenuSeparator />
                    <DropdownMenuItem onClick={cycleFontSize} className="gap-2">
                      <Type className="w-4 h-4" />
                      Font Size: {fontSizeLabel[fontSize]}
                    </DropdownMenuItem>
                    <DropdownMenuItem
                      onClick={toggleContrastMode}
                      className="gap-2"
                    >
                      <Contrast className="w-4 h-4" />
                      Contrast: {contrastMode === "normal" ? "Normal" : "High"}
                    </DropdownMenuItem>
                  </DropdownMenuContent>
                </DropdownMenu>

                {/* Language selector */}
                {isSupported && (
                  <DropdownMenu>
                    <DropdownMenuTrigger asChild>
                      <Button
                        variant="ghost"
                        size="icon"
                        className="h-8 w-8"
                        aria-label="Select language"
                      >
                        <Languages className="w-4 h-4" />
                      </Button>
                    </DropdownMenuTrigger>
                    <DropdownMenuContent align="end">
                      <DropdownMenuLabel>Voice Language</DropdownMenuLabel>
                      <DropdownMenuSeparator />
                      {SUPPORTED_LANGUAGES.map((lang) => (
                        <DropdownMenuItem
                          key={lang.code}
                          onClick={() => setVoiceLanguage(lang.code)}
                          className={cn(
                            voiceLanguage === lang.code && "bg-accent"
                          )}
                        >
                          {lang.name}
                        </DropdownMenuItem>
                      ))}
                    </DropdownMenuContent>
                  </DropdownMenu>
                )}

                <Button
                  variant="ghost"
                  size="icon"
                  onClick={handleClose}
                  className="h-8 w-8"
                  aria-label="Close chat"
                >
                  <X className="w-4 h-4" />
                </Button>
              </div>
            </div>
          </CardHeader>

          {/* Messages */}
          <CardContent className="flex-1 overflow-hidden p-4">
            <ScrollArea ref={scrollRef} className="h-full pr-4">
              {messages.length === 0 ? (
                <div className="flex flex-col items-center justify-center h-full text-center">
                  <Bot className="w-16 h-16 text-muted-foreground mb-4" />
                  <h3
                    className={cn(
                      "text-lg font-semibold mb-2",
                      fontSizeClass
                    )}
                  >
                    Welcome to MediAI
                  </h3>
                  <p
                    className={cn(
                      "text-sm text-muted-foreground mb-6",
                      fontSizeClass
                    )}
                  >
                    Ask me about symptoms, appointments, or general health
                    questions
                  </p>
                  <div className="grid grid-cols-2 gap-2 w-full">
                    {suggestedQuestions.map((q, i) => (
                      <Button
                        key={i}
                        variant="outline"
                        size="sm"
                        onClick={() => handleSuggestedQuestion(q.text)}
                        className={cn(
                          "h-auto py-3 px-3 text-left flex flex-col items-start gap-1",
                          fontSizeClass
                        )}
                      >
                        <q.icon className="w-4 h-4 text-primary" />
                        <span className="text-xs font-medium">{q.label}</span>
                      </Button>
                    ))}
                  </div>
                </div>
              ) : (
                <div className="space-y-1">
                  {messages.map((message, index) =>
                    renderMessage(message, index)
                  )}
                  {isLoading && (
                    <div className="flex gap-3 mb-4">
                      <div className="flex-shrink-0 w-8 h-8 rounded-full bg-accent flex items-center justify-center">
                        <Bot className="w-4 h-4 text-accent-foreground" />
                      </div>
                      <div className="flex items-center gap-2 px-4 py-2 rounded-2xl bg-muted">
                        <Loader2 className="w-4 h-4 animate-spin" />
                        <span className={cn("text-sm", fontSizeClass)}>
                          Thinking...
                        </span>
                      </div>
                    </div>
                  )}
                  {interimTranscript && (
                    <div className="flex gap-3 mb-4 flex-row-reverse">
                      <div className="flex-shrink-0 w-8 h-8 rounded-full bg-primary flex items-center justify-center">
                        <User className="w-4 h-4 text-primary-foreground" />
                      </div>
                      <div className="max-w-[80%] text-right">
                        <div className="rounded-2xl px-4 py-2 bg-primary/50 text-primary-foreground rounded-br-sm">
                          <p className="whitespace-pre-wrap italic">
                            {interimTranscript}
                          </p>
                        </div>
                      </div>
                    </div>
                  )}
                </div>
              )}
            </ScrollArea>
          </CardContent>

          {/* Input Area */}
          <CardContent className="flex-shrink-0 p-4 border-t">
            {/* Image preview */}
            {imagePreview && (
              <div className="mb-3 relative inline-block">
                <img
                  src={imagePreview}
                  alt="Selected"
                  className="max-h-20 rounded border"
                />
                <Button
                  variant="destructive"
                  size="icon"
                  className="absolute -top-2 -right-2 h-6 w-6 rounded-full"
                  onClick={handleRemoveImage}
                >
                  <X className="w-3 h-3" />
                </Button>
              </div>
            )}

            <form onSubmit={handleSubmit} className="flex gap-2">
              <Button
                type="button"
                variant="outline"
                size="icon"
                onClick={() => fileInputRef.current?.click()}
                disabled={isLoading}
                aria-label="Upload image"
              >
                <Image className="w-4 h-4" />
              </Button>

              {isSupported && (
                <Button
                  type="button"
                  variant={isListening ? "default" : "outline"}
                  size="icon"
                  onClick={toggleListening}
                  disabled={isLoading}
                  aria-label={
                    isListening ? "Stop listening" : "Start voice input"
                  }
                  className={cn(isListening && "animate-pulse")}
                >
                  {isListening ? (
                    <MicOff className="w-4 h-4" />
                  ) : (
                    <Mic className="w-4 h-4" />
                  )}
                </Button>
              )}

              <Input
                ref={inputRef}
                type="text"
                placeholder="Type your message..."
                value={input}
                onChange={(e) => setInput(e.target.value)}
                disabled={isLoading}
                className={cn("flex-1", fontSizeClass)}
                aria-label="Chat message input"
              />

              <Button
                type="submit"
                disabled={(!input.trim() && !selectedImage) || isLoading}
                size="icon"
                aria-label="Send message"
              >
                <Send className="w-4 h-4" />
              </Button>
            </form>

            {/* Emergency info */}
            <div className="mt-3 flex items-center justify-center gap-2 text-xs text-muted-foreground">
              <AlertTriangle className="w-3 h-3" />
              <span className={fontSizeClass}>
                Emergency? Call {EMERGENCY_NUMBER}
              </span>
            </div>
          </CardContent>
        </Card>
      </div>
    </>
  );
} 