/**
 * aiDetector.js - AI-Generated Text Detection
 * Detects if text was written by AI or humans using heuristics and patterns
 */

/**
 * Comprehensive AI Detection
 * @param {string} text - Input text to analyze
 * @returns {Promise<Object>} - AI detection results
 */
export async function detectAIGenerated(text) {
    if (!text || text.length < 50) {
        return {
            aiProbability: 0,
            flags: ['Text quá ngắn để phân tích'],
            indicators: [],
            confidence: 0.3
        };
    }
    
    const results = {
        aiProbability: 0,
        flags: [],
        indicators: [],
        confidence: 0.7,
        details: {}
    };
    
    // 1. Analyze sentence structure
    const sentenceAnalysis = analyzeSentenceStructure(text);
    results.details.sentenceAnalysis = sentenceAnalysis;
    
    // 2. Detect repetitive patterns
    const repetitionAnalysis = detectRepetitivePatterns(text);
    results.details.repetitionAnalysis = repetitionAnalysis;
    
    // 3. Analyze vocabulary diversity
    const vocabAnalysis = analyzeVocabularyDiversity(text);
    results.details.vocabAnalysis = vocabAnalysis;
    
    // 4. Detect AI-specific phrases
    const phraseAnalysis = detectAIPhrases(text);
    results.details.phraseAnalysis = phraseAnalysis;
    
    // 5. Analyze paragraph structure
    const structureAnalysis = analyzeTextStructure(text);
    results.details.structureAnalysis = structureAnalysis;
    
    // Calculate composite AI probability
    const probabilityScore = calculateAIProbability(results.details);
    results.aiProbability = probabilityScore;
    
    // Generate flags based on indicators
    generateAIFlags(results);
    
    return results;
}

/**
 * Analyze sentence structure for AI patterns
 * @param {string} text - Input text
 * @returns {Object} - Analysis results
 */
function analyzeSentenceStructure(text) {
    const sentences = text.split(/[.!?]+/).filter(s => s.trim().length > 0);
    
    if (sentences.length === 0) {
        return { avgLength: 0, variance: 0, score: 0 };
    }
    
    const sentenceLengths = sentences.map(s => s.trim().split(/\s+/).length);
    const avgLength = sentenceLengths.reduce((a, b) => a + b, 0) / sentenceLengths.length;
    
    // Calculate variance (AI often uses very uniform sentence lengths)
    const variance = sentenceLengths.reduce((sum, len) => 
        sum + Math.pow(len - avgLength, 2), 0
    ) / sentenceLengths.length;
    
    // Low variance (< 5) suggests AI-like uniformity
    const uniformityScore = Math.max(0, Math.min(100, 100 - (variance * 2)));
    
    return {
        count: sentences.length,
        avgLength: avgLength.toFixed(1),
        variance: variance.toFixed(2),
        uniformityScore: uniformityScore.toFixed(1),
        assessment: variance < 5 ? 'High uniformity (AI indicator)' : 'Natural variation'
    };
}

/**
 * Detect repetitive patterns (AI likes repetition)
 * @param {string} text - Input text
 * @returns {Object} - Analysis results
 */
function detectRepetitivePatterns(text) {
    const words = text.toLowerCase().split(/\s+/);
    const phrases = [];
    
    // Find repeated phrases (3-5 words)
    for (let i = 0; i < words.length - 4; i++) {
        const phrase = words.slice(i, i + 3).join(' ');
        phrases.push(phrase);
    }
    
    // Count phrase frequency
    const phraseFreq = {};
    let maxFreq = 0;
    phrases.forEach(phrase => {
        phraseFreq[phrase] = (phraseFreq[phrase] || 0) + 1;
        maxFreq = Math.max(maxFreq, phraseFreq[phrase]);
    });
    
    // Calculate repetition score
    const uniquePhrases = Object.keys(phraseFreq).length;
    const totalPhrases = phrases.length || 1;
    const uniqueRatio = uniquePhrases / totalPhrases;
    
    // AI often has low unique ratio (high repetition)
    const repetitionScore = Math.max(0, 100 - (uniqueRatio * 100));
    
    const mostRepeated = Object.entries(phraseFreq)
        .sort((a, b) => b[1] - a[1])
        .slice(0, 3)
        .map(([phrase, freq]) => `"${phrase}" (${freq}x)`);
    
    return {
        uniquePhrases,
        totalPhrases,
        uniqueRatio: uniqueRatio.toFixed(2),
        repetitionScore: Math.min(100, repetitionScore).toFixed(1),
        mostRepeated,
        assessment: repetitionScore > 30 ? 'High repetition (AI indicator)' : 'Normal repetition'
    };
}

/**
 * Analyze vocabulary diversity
 * @param {string} text - Input text
 * @returns {Object} - Analysis results
 */
function analyzeVocabularyDiversity(text) {
    const words = text.toLowerCase()
        .replace(/[^\w\sàáảãạèéẻẽẹìíỉĩịòóỏõộờớởỡợùúủũụưứựữỳýỷỹþđ]/g, ' ')
        .split(/\s+/)
        .filter(w => w.length > 2);
    
    if (words.length === 0) return { diversity: 0 };
    
    const uniqueWords = new Set(words);
    const diversityScore = (uniqueWords.size / words.length) * 100;
    
    // AI often uses simpler, more repetitive vocabulary
    // Natural text typically has 50-70% unique words
    let diversityAssessment = 'Normal';
    let aiIndicator = 0;
    
    if (diversityScore < 40) {
        diversityAssessment = 'Low diversity (AI indicator)';
        aiIndicator = 30;
    } else if (diversityScore > 75) {
        diversityAssessment = 'Very high diversity (Human-like)';
        aiIndicator = -20;
    }
    
    return {
        totalWords: words.length,
        uniqueWords: uniqueWords.size,
        diversityScore: diversityScore.toFixed(1),
        assessment: diversityAssessment,
        aiIndicator
    };
}

/**
 * Detect AI-specific phrases and patterns
 * @param {string} text - Input text
 * @returns {Object} - Analysis results
 */
function detectAIPhrases(text) {
    const aiPhrases = [
        // Filler phrases
        { phrase: 'nói cách khác', weight: 8 },
        { phrase: 'có thể nói', weight: 7 },
        { phrase: 'điều quan trọng là', weight: 6 },
        { phrase: 'tóm lại', weight: 8 },
        { phrase: 'tóm gọn', weight: 8 },
        { phrase: 'có thể kết luận', weight: 7 },
        
        // Overly formal patterns
        { phrase: 'trong bối cảnh', weight: 6 },
        { phrase: 'do những lý do này', weight: 7 },
        { phrase: 'được coi là', weight: 5 },
        { phrase: 'cho phép chúng tôi', weight: 8 },
        
        // AI transition markers
        { phrase: 'hơn nữa', weight: 5 },
        { phrase: 'thêm vào đó', weight: 5 },
        { phrase: 'như đã đề cập', weight: 7 },
        
        // Hedging language
        { phrase: 'có thể', weight: 3 },
        { phrase: 'dường như', weight: 3 },
        { phrase: 'có khả năng', weight: 3 },
        { phrase: 'theo nhiều cách', weight: 6 }
    ];
    
    let totalScore = 0;
    let foundPhrases = [];
    const lowerText = text.toLowerCase();
    
    aiPhrases.forEach(({ phrase, weight }) => {
        const regex = new RegExp(`\\b${phrase}\\b`, 'gi');
        const matches = lowerText.match(regex) || [];
        if (matches.length > 0) {
            totalScore += matches.length * weight;
            foundPhrases.push(`${phrase} (${matches.length}x)`);
        }
    });
    
    // Normalize score to 0-100
    const wordCount = text.split(/\s+/).length;
    const finalScore = Math.min(100, (totalScore / (wordCount / 10)));
    
    return {
        aiPhraseScore: finalScore.toFixed(1),
        phrasesFound: foundPhrases,
        count: foundPhrases.length,
        assessment: finalScore > 30 
            ? 'Multiple AI indicators detected'
            : 'Few AI phrase markers'
    };
}

/**
 * Analyze text structure
 * @param {string} text - Input text
 * @returns {Object} - Analysis results
 */
function analyzeTextStructure(text) {
    const paragraphs = text.split(/\n\n+/).filter(p => p.trim().length > 0);
    const sentences = text.split(/[.!?]+/).filter(s => s.trim().length > 0);
    
    // Analyze paragraph organization
    let perfectStructure = true;
    let structureScore = 0;
    
    paragraphs.forEach(para => {
        const paraLength = para.split(/\s+/).length;
        // AI often creates very balanced paragraph length
        if (paraLength < 15 || paraLength > 150) {
            perfectStructure = false;
        }
    });
    
    // Check for list-like structures (AI preference)
    const bulletPoints = text.match(/^\s*[-•*]\s/gm) || [];
    const numberedItems = text.match(/^\s*\d+\.\s/gm) || [];
    
    // Calculate structure score
    if (perfectStructure && paragraphs.length > 2) {
        structureScore = 40;  // Too perfect = AI indicator
    }
    
    return {
        paragraphCount: paragraphs.length,
        avgParagraphLength: paragraphs.length > 0 
            ? (sentences.length / paragraphs.length).toFixed(1)
            : 0,
        bulletPoints: bulletPoints.length,
        numberedItems: numberedItems.length,
        perfectStructure,
        structureScore,
        assessment: structureScore > 25 
            ? 'Over-organized structure (AI indicator)'
            : 'Natural text organization'
    };
}

/**
 * Calculate composite AI probability
 * @param {Object} details - Analysis details from all checks
 * @returns {number} - AI probability 0-100
 */
function calculateAIProbability(details) {
    let score = 0;
    let weights = 0;
    
    // Sentence uniformity (20% weight)
    const sentenceScore = parseFloat(details.sentenceAnalysis.uniformityScore || 0);
    score += sentenceScore * 0.2;
    weights += 0.2;
    
    // Repetition (20% weight)
    const repetitionScore = parseFloat(details.repetitionAnalysis.repetitionScore || 0);
    score += repetitionScore * 0.2;
    weights += 0.2;
    
    // Vocabulary diversity (15% weight)
    const vocabScore = 100 - parseFloat(details.vocabAnalysis.diversityScore || 50);
    score += vocabScore * 0.15;
    weights += 0.15;
    
    // AI phrases (25% weight)
    const phraseScore = parseFloat(details.phraseAnalysis.aiPhraseScore || 0);
    score += phraseScore * 0.25;
    weights += 0.25;
    
    // Structure (20% weight)
    const structureScore = details.structureAnalysis.structureScore || 0;
    score += structureScore * 0.2;
    weights += 0.2;
    
    // Normalize
    const finalScore = weights > 0 ? score / weights : 0;
    return Math.min(100, Math.max(0, finalScore));
}

/**
 * Generate AI detection flags
 * @param {Object} results - Results object to populate
 */
function generateAIFlags(results) {
    const { aiProbability, details } = results;
    
    if (aiProbability > 70) {
        results.flags.push('🤖 Xác suất cao: Văn bản do AI viết (70%+)');
        results.indicators.push('multiple strong indicators');
    } else if (aiProbability > 50) {
        results.flags.push('⚠️ Xác suất trung bình: Có thể do AI viết');
        results.indicators.push('several indicators detected');
    } else if (aiProbability > 30) {
        results.flags.push('ℹ️ Xác suất thấp: Có thể là con người');
        results.indicators.push('some AI-like patterns');
    } else {
        results.flags.push('✓ Rất có thể là tác phẩm của con người');
        results.indicators.push('natural human patterns');
    }
    
    // Add specific indicators
    if (parseFloat(details.sentenceAnalysis.uniformityScore) > 80) {
        results.indicators.push('Câu quá đồng nhất');
    }
    if (parseFloat(details.repetitionAnalysis.repetitionScore) > 50) {
        results.indicators.push('Lặp lại quá nhiều');
    }
    if (parseFloat(details.vocabAnalysis.diversityScore) < 40) {
        results.indicators.push('Từ vựng hạn chế');
    }
    if (details.phraseAnalysis.count > 5) {
        results.indicators.push(`${details.phraseAnalysis.count} cụm từ AI điển hình`);
    }
}

/**
 * Compare with known AI writing styles
 * @param {string} text - Input text
 * @param {string} aiModel - AI model name ('gpt', 'claude', 'gemini', etc.)
 * @returns {Object} - Comparison results
 */
export function identifyAIModel(text) {
    // Pattern analysis for different AI models
    // This is simplified - real implementation would need more patterns
    
    const patterns = {
        gpt: {
            markers: ['as an ai', 'i appreciate', 'i cannot', 'thank you for'],
            signatures: ['on one hand', 'on the other hand', 'moreover']
        },
        claude: {
            markers: ['i appreciate the question', 'thoughtful'],
            signatures: ['interesting point', 'nuanced']
        },
        gemini: {
            markers: ['helpful answer', 'comprehensive'],
            signatures: ['detailed information']
        }
    };
    
    const detectedModels = {};
    const lowerText = text.toLowerCase();
    
    Object.entries(patterns).forEach(([model, { markers, signatures }]) => {
        let score = 0;
        markers.forEach(marker => {
            if (lowerText.includes(marker)) score += 5;
        });
        signatures.forEach(sig => {
            if (lowerText.includes(sig)) score += 3;
        });
        if (score > 0) detectedModels[model] = score;
    });
    
    return {
        possibleModel: Object.keys(detectedModels).length > 0
            ? Object.entries(detectedModels)
                .sort((a, b) => b[1] - a[1])[0][0]
            : 'unknown',
        scores: detectedModels,
        confidence: Object.keys(detectedModels).length > 0 ? 'low' : 'very low'
    };
}

export default {
    detectAIGenerated,
    analyzeSentenceStructure,
    detectRepetitivePatterns,
    analyzeVocabularyDiversity,
    detectAIPhrases,
    analyzeTextStructure,
    calculateAIProbability,
    identifyAIModel
};
