import { useState, useCallback } from "react";
import { useToast } from "@/hooks/use-toast";
import { useAuth } from "@/hooks/useAuth";
import { getToken } from "@/api/authService";
import { API_ENDPOINTS } from "@/api/config";

// Default to python backend in this project
const BACKEND_TYPE = import.meta.env.VITE_BACKEND_TYPE || "python";
const PYTHON_API_URL = import.meta.env.VITE_PYTHON_API_URL || "http://localhost:8000";

const CHAT_URL =
  BACKEND_TYPE === "python"
    ? API_ENDPOINTS.chatbot || `${PYTHON_API_URL}/api/chatbot`
    : `${import.meta.env.VITE_SUPABASE_URL}/functions/v1/hospital-chatbot`;

export function useChatbot(patientId) {
	const { user } = useAuth();
	const [messages, setMessages] = useState([]);
	const [isLoading, setIsLoading] = useState(false);
	const { toast } = useToast();

	const sendMessage = useCallback(
		async (input, imageBase64) => {
			if (!input && !imageBase64) {
				return;
			}

			const userMsg = {
				role: "user",
				content: input,
				imageUrl: imageBase64,
			};

			setMessages((prev) => [...prev, userMsg]);
			setIsLoading(true);

			let assistantContent = "";

			const updateAssistant = (chunk) => {
				assistantContent += chunk;

				let actions;
				let displayContent = assistantContent;
				const actionMatches = assistantContent.match(/\[ACTION:([^\]]+)\]/g);

				if (actionMatches) {
					actions = actionMatches
						.map((match) => {
							const actionStr = match.replace(/\[ACTION:|]/g, "");
							const [label, action, ...dataParts] = actionStr.split("|");
							let data;

							if (dataParts.length) {
								const jsonString = dataParts.join("|");
								try {
									data = JSON.parse(jsonString);
								} catch {
									data = undefined;
								}
							}

							return {
								label: label.trim(),
								action: action.trim(),
								data,
							};
						})
						.filter(Boolean);

					displayContent = assistantContent.replace(/\[ACTION:[^\]]+\]/g, "").trim();
				}

				setMessages((prev) => {
					const last = prev[prev.length - 1];
					if (last && last.role === "assistant") {
						return prev.map((m, index) =>
							index === prev.length - 1 ? { ...m, content: displayContent, actions } : m
						);
					}

					return [...prev, { role: "assistant", content: displayContent, actions }];
				});
			};

			try {
				const headers = {
					"Content-Type": "application/json",
				};

				if (BACKEND_TYPE === "python") {
					const token = getToken?.();
					if (token) headers["Authorization"] = `Bearer ${token}`;
				} else {
					headers["Authorization"] = `Bearer ${import.meta.env.VITE_SUPABASE_PUBLISHABLE_KEY}`;
				}

				const bodyPayload = BACKEND_TYPE === "python"
					? {
						messages: [...messages, userMsg].map((m) => ({ role: m.role, content: m.content })),
						patient_id: patientId,
						user_id: user?.id,
					  }
					: {
						messages: [...messages, userMsg].map((m) =>
							m.imageUrl
								? {
									  role: m.role,
									  content: [
										  { type: "text", text: m.content },
										  { type: "image_url", image_url: { url: m.imageUrl } },
									  ],
								  }
								: { role: m.role, content: m.content }
						),
						patientId,
						userId: user?.id,
						hasImage: Boolean(imageBase64),
					  };

				const resp = await fetch(CHAT_URL, {
					method: "POST",
					headers,
					body: JSON.stringify(bodyPayload),
				});

				if (!resp.ok) {
					let errorMessage = "Failed to get response";
					try {
						const errorData = await resp.json();
						errorMessage = errorData.error || errorMessage;
					} catch {
						// ignore
					}
					throw new Error(errorMessage);
				}

				if (BACKEND_TYPE === "python") {
					const data = await resp.json();
					if (data?.message) updateAssistant(data.message);
				} else {
					if (!resp.body) {
						throw new Error("No response body");
					}
					const reader = resp.body.getReader();
					const decoder = new TextDecoder();
					let textBuffer = "";

					while (true) {
						const { done, value } = await reader.read();
						if (done) break;

						textBuffer += decoder.decode(value, { stream: true });

						let newlineIndex;
						while ((newlineIndex = textBuffer.indexOf("\n")) !== -1) {
							let line = textBuffer.slice(0, newlineIndex);
							textBuffer = textBuffer.slice(newlineIndex + 1);

							if (line.endsWith("\r")) {
								line = line.slice(0, -1);
							}

							if (line.startsWith(":")) continue;
							if (line.trim() === "") continue;
							if (!line.startsWith("data: ")) continue;

							const jsonStr = line.slice(6).trim();
							if (jsonStr === "[DONE]") {
								newlineIndex = -1;
								break;
							}

							try {
								const parsed = JSON.parse(jsonStr);
								const contentChunk = parsed.choices?.[0]?.delta?.content ?? "";
								if (contentChunk) {
									updateAssistant(contentChunk);
								}
							} catch {
								textBuffer = `${line}\n${textBuffer}`;
								break;
							}
						}
					}

					if (textBuffer.trim()) {
						for (let raw of textBuffer.split("\n")) {
							if (!raw) continue;
							if (raw.endsWith("\r")) raw = raw.slice(0, -1);
							if (raw.startsWith(":")) continue;
							if (raw.trim() === "") continue;
							if (!raw.startsWith("data: ")) continue;

							const jsonStr = raw.slice(6).trim();
							if (jsonStr === "[DONE]") continue;

							try {
								const parsed = JSON.parse(jsonStr);
								const contentChunk = parsed.choices?.[0]?.delta?.content ?? "";
								if (contentChunk) {
									updateAssistant(contentChunk);
								}
							} catch {
								// ignore
							}
						}
					}
				}
			} catch (error) {
				console.error("Chat error:", error);
				toast({
					title: "Chat Error",
					description: error instanceof Error ? error.message : "Failed to send message",
					variant: "destructive",
				});

				setMessages((prev) =>
					prev.map((m, index) =>
						index === prev.length - 1 && m.role === "user" ? { ...m, error: true } : m
					)
				);
			} finally {
				setIsLoading(false);
			}
		},
		[messages, patientId, user, toast]
	);

	const retryMessage = useCallback(
		(messageIndex) => {
			const msg = messages[messageIndex];
			if (msg && msg.role === "user" && msg.error) {
				setMessages((prev) => prev.filter((_, index) => index !== messageIndex));
				sendMessage(msg.content, msg.imageUrl);
			}
		},
		[messages, sendMessage]
	);

	const clearMessages = useCallback(() => {
		setMessages([]);
	}, []);

	return {
		messages,
		isLoading,
		sendMessage,
		clearMessages,
		retryMessage,
	};
}