import { useState } from "react";

export default function YogaQuery() {
    const [query, setQuery] = useState("");
    const [answer, setAnswer] = useState("");
    const [sources, setSources] = useState([]);
    const [loading, setLoading] = useState(false);
    const [showAnswer, setShowAnswer] = useState(false);
    const [feedbackGiven, setFeedbackGiven] = useState(null);

    const handleAsk = async () => {
        if (!query.trim()) return;

        setLoading(true);
        setShowAnswer(false);
        setFeedbackGiven(null); // Reset feedback

        try {
            // Call the backend API
            const res = await fetch("http://localhost:5000/api/chat", {
                method: "POST",
                headers: { "Content-Type": "application/json" },
                body: JSON.stringify({ query })
            });

            const data = await res.json();
            console.log("Backend response:", data);

            // Backend returns 'answer' field
            setAnswer(data.answer || "No answer received");
            setSources(data.context?.map(c => c.metadata?.source) || []);
            setShowAnswer(true);
        } catch (err) {
            console.error("API Error:", err);
            setAnswer("Something went wrong. Please try again.");
            setSources([]);
            setShowAnswer(true);
        } finally {
            setLoading(false);
        }
    };

    const sendFeedback = async (value) => {
        try {
            await fetch("http://localhost:5000/api/feedback", {
                method: "POST",
                headers: { "Content-Type": "application/json" },
                body: JSON.stringify({ query, feedback: value })
            });
            setFeedbackGiven(value); // Mark as given
            console.log("Feedback sent:", value);
        } catch (err) {
            console.error("Feedback error:", err);
        }
    };

    return (
        <div className="container">
            <h1 className="title">Yoga AI Assistant</h1>

            {/* Query Input */}
            <div className="query-box">
                <textarea
                    placeholder="Ask anything about yoga"
                    value={query}
                    onChange={(e) => setQuery(e.target.value)}
                />
                <button onClick={handleAsk}>Ask</button>
            </div>

            {/* Loading */}
            {loading && <div className="spinner"></div>}

            {/* Response */}
            {showAnswer && !loading && (
                <div className="response fade-in">
                    <div className="answer-block">
                        <h3>AI Answer</h3>
                        <p>{answer}</p>
                    </div>

                    {sources.length > 0 && (
                        <div className="sources-block">
                            <h4>Sources used</h4>
                            <ul>
                                {sources.map((src, index) => (
                                    <li key={index}>
                                        Source {index + 1}: {src}
                                    </li>
                                ))}
                            </ul>
                        </div>
                    )}

                    {/* Feedback */}
                    <div className="feedback">
                        <span>Was this helpful?</span>
                        <button onClick={() => sendFeedback("yes")}>👍</button>
                        <button onClick={() => sendFeedback("no")}>👎</button>
                    </div>
                </div>
            )}
        </div>
    );
}
