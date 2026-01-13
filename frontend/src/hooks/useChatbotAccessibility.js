import { useState, useEffect, useCallback } from "react";

export const STORAGE_KEY = "chatbot-accessibility";

const fontSizeMap = {
	small: "text-xs",
	medium: "text-sm",
	large: "text-base",
	xlarge: "text-lg",
};

const fontSizeValues = {
	small: "0.75rem",
	medium: "0.875rem",
	large: "1rem",
	xlarge: "1.125rem",
};

export function useChatbotAccessibility() {
	const [fontSize, setFontSize] = useState("medium");
	const [contrastMode, setContrastMode] = useState("normal");

	useEffect(() => {
		try {
			const saved = localStorage.getItem(STORAGE_KEY);
			if (saved) {
				const settings = JSON.parse(saved);
				setFontSize(settings.fontSize || "medium");
				setContrastMode(settings.contrastMode || "normal");
			}
		} catch {
		}
	}, []);

	useEffect(() => {
		const settings = { fontSize, contrastMode };
		localStorage.setItem(STORAGE_KEY, JSON.stringify(settings));
	}, [fontSize, contrastMode]);

	const cycleFontSize = useCallback(() => {
		const sizes = ["small", "medium", "large", "xlarge"];
		const currentIndex = sizes.indexOf(fontSize);
		const nextIndex = (currentIndex + 1) % sizes.length;
		setFontSize(sizes[nextIndex]);
	}, [fontSize]);

	const toggleContrastMode = useCallback(() => {
		setContrastMode((prev) => (prev === "normal" ? "high" : "normal"));
	}, []);

	return {
		fontSize,
		setFontSize,
		contrastMode,
		setContrastMode,
		cycleFontSize,
		toggleContrastMode,
		fontSizeClass: fontSizeMap[fontSize] || fontSizeMap.medium,
		fontSizeValue: fontSizeValues[fontSize] || fontSizeValues.medium,
	};
}