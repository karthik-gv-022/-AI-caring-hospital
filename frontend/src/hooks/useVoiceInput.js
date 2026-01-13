import { useState, useCallback, useRef, useEffect } from "react";

export const SUPPORTED_LANGUAGES = [
	{ code: "en-IN", label: "English (India)", flag: "🇮🇳" },
	{ code: "ta-IN", label: "தமிழ் (Tamil)", flag: "🇮🇳" },
	{ code: "te-IN", label: "తెలుగు (Telugu)", flag: "🇮🇳" },
	{ code: "kn-IN", label: "ಕನ್ನಡ (Kannada)", flag: "🇮🇳" },
	{ code: "ml-IN", label: "മലയാളം (Malayalam)", flag: "🇮🇳" },
	{ code: "en-US", label: "English (US)", flag: "🇺🇸" },
];

export function useVoiceInput(options = {}) {
	const {
		onResult,
		onError,
		continuous = false,
		language = "en-IN",
	} = options;

	const [isListening, setIsListening] = useState(false);
	const [isSupported, setIsSupported] = useState(false);
	const [transcript, setTranscript] = useState("");
	const [interimTranscript, setInterimTranscript] = useState("");
	const [currentLanguage, setCurrentLanguage] = useState(language);

	const recognitionRef = useRef(null);

	const onResultRef = useRef(onResult);
	const onErrorRef = useRef(onError);

	useEffect(() => {
		onResultRef.current = onResult;
		onErrorRef.current = onError;
	}, [onResult, onError]);

	const createRecognition = useCallback(() => {
		const SpeechRecognitionClass = window.SpeechRecognition || window.webkitSpeechRecognition;

		if (!SpeechRecognitionClass) {
			return null;
		}

		const recognition = new SpeechRecognitionClass();
		recognition.continuous = continuous;
		recognition.interimResults = true;
		recognition.lang = currentLanguage;

		recognition.onresult = (event) => {
			let interim = "";
			let final = "";

			for (let i = event.resultIndex; i < event.results.length; i++) {
				const result = event.results[i];
				if (result.isFinal) {
					final += result[0].transcript;
				} else {
					interim += result[0].transcript;
				}
			}

			setInterimTranscript(interim);

			if (final) {
				setTranscript((prev) => prev + final);
				onResultRef.current?.(final);
			}
		};

		recognition.onerror = (event) => {
			console.error("Speech recognition error:", event.error);
			setIsListening(false);

			let errorMessage = "Speech recognition error";

			switch (event.error) {
				case "not-allowed":
					errorMessage = "Microphone access denied. Please allow microphone access.";
					break;
				case "no-speech":
					errorMessage = "No speech detected. Please try again.";
					break;
				case "network":
					errorMessage = "Network error. Please check your connection.";
					break;
				case "aborted":
					errorMessage = "Speech recognition was aborted.";
					break;
			}

			onErrorRef.current?.(errorMessage);
		};

		recognition.onend = () => {
			setIsListening(false);
			setInterimTranscript("");
		};

		return recognition;
	}, [continuous, currentLanguage]);

	useEffect(() => {
		const SpeechRecognitionClass = window.SpeechRecognition || window.webkitSpeechRecognition;
		setIsSupported(!!SpeechRecognitionClass);
	}, []);

	useEffect(() => {
		return () => {
			if (recognitionRef.current) {
				recognitionRef.current.abort();
				recognitionRef.current = null;
			}
		};
	}, []);

	const changeLanguage = useCallback((newLanguage) => {
		if (isListening && recognitionRef.current) {
			recognitionRef.current.stop();
		}
		setCurrentLanguage(newLanguage);
	}, [isListening]);

	const startListening = useCallback(() => {
		if (!isSupported) return;

		if (recognitionRef.current) {
			recognitionRef.current.abort();
		}

		recognitionRef.current = createRecognition();

		if (!recognitionRef.current) return;

		try {
			setTranscript("");
			setInterimTranscript("");
			recognitionRef.current.start();
			setIsListening(true);
		} catch (error) {
			console.error("Error starting speech recognition:", error);
			onErrorRef.current?.("Failed to start speech recognition");
		}
	}, [isSupported, createRecognition]);

	const stopListening = useCallback(() => {
		if (!recognitionRef.current) return;

		try {
			recognitionRef.current.stop();
			setIsListening(false);
		} catch (error) {
			console.error("Error stopping speech recognition:", error);
		}
	}, []);

	const toggleListening = useCallback(() => {
		if (isListening) {
			stopListening();
		} else {
			startListening();
		}
	}, [isListening, startListening, stopListening]);

	return {
		isListening,
		isSupported,
		transcript,
		interimTranscript,
		currentLanguage,
		startListening,
		stopListening,
		toggleListening,
		changeLanguage,
		resetTranscript: () => setTranscript(""),
	};
}
 