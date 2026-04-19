/**
 * styleAnalyzer.js - Advanced Style Analysis for Fake News Detection
 * Detects clickbait, sensational language, and emotional manipulation
 */

import { advancedTokenize, isSensationalWord } from './vietnameseNLP.js';

/**
 * Comprehensive Style Analysis
 * @param {string} text - Input text
 * @returns {Object} - Analysis results including penalty and flags
 */
export async function analyzeStyle(text) {
    if (!text || text.length < 10) {
        return {
            penalty: 0,
            flags: ['Text quá ngắn để phân tích'],
            redWords: [],
            metrics: {
                sensationalDensity: 0,
                capitalizationAbuse: 0,
                punctuationAbuse: 0,
                emotionalLanguage: 0
            }
        };
    }
    
    const tokens = advancedTokenize(text);
    const results = {
        penalty: 0,
        flags: [],
        redWords: [],
        metrics: {
            sensationalDensity: 0,
            capitalizationAbuse: 0,
            punctuationAbuse: 0,
            emotionalLanguage: 0
        }
    };
    
    // 1. Detect sensational words
    const sensationalAnalysis = analyzeSensationalWords(text, tokens);
    results.metrics.sensationalDensity = sensationalAnalysis.density;
    results.redWords.push(...sensationalAnalysis.words);
    if (sensationalAnalysis.penalty > 0) {
        results.penalty += sensationalAnalysis.penalty;
        results.flags.push(
            `⚠️ Mật độ từ ngữ giật gân cao: ${sensationalAnalysis.density.toFixed(1)}% ` +
            `(${sensationalAnalysis.count} từ)`
        );
    }
    
    // 2. Detect capitalization abuse
    const capsAnalysis = analyzeCapitalization(text, tokens);
    results.metrics.capitalizationAbuse = capsAnalysis.percentage;
    results.redWords.push(...capsAnalysis.words);
    if (capsAnalysis.penalty > 0) {
        results.penalty += capsAnalysis.penalty;
        results.flags.push(
            `⚠️ Viết hoa lạm dụng: ${capsAnalysis.percentage.toFixed(1)}% chữ hoa ` +
            `(${capsAnalysis.count} từ toàn hoa)`
        );
    }
    
    // 3. Detect punctuation abuse
    const punctAnalysis = analyzePunctuation(text);
    results.metrics.punctuationAbuse = punctAnalysis.score;
    if (punctAnalysis.penalty > 0) {
        results.penalty += punctAnalysis.penalty;
        results.flags.push(...punctAnalysis.flags);
    }
    
    // 4. Detect emotional language
    const emotionalAnalysis = analyzeEmotionalLanguage(text, tokens);
    results.metrics.emotionalLanguage = emotionalAnalysis.intensity;
    if (emotionalAnalysis.penalty > 0) {
        results.penalty += emotionalAnalysis.penalty;
        results.flags.push(...emotionalAnalysis.flags);
    }
    
    // 5. Detect manipulation patterns
    const manipulationAnalysis = detectManipulationPatterns(text);
    if (manipulationAnalysis.penalty > 0) {
        results.penalty += manipulationAnalysis.penalty;
        results.flags.push(...manipulationAnalysis.flags);
    }
    
    // Cap penalty at 50 points
    results.penalty = Math.min(50, results.penalty);
    
    // Remove duplicates from redWords
    results.redWords = [...new Set(results.redWords)];
    
    return results;
}

/**
 * Analyze sensational words
 * @param {string} text - Input text
 * @param {Object[]} tokens - Tokenized text
 * @returns {Object} - Analysis results
 */
function analyzeSensationalWords(text, tokens) {
    const sensationalWords = [
        'sốc', 'kinh hoàng', 'khẩn cấp', 'bí mật', 'động trời',
        'nguy kịch', 'hiếm gặp', 'chết người', 'thảm họa', 'phỏng',
        'sốt', 'siêu phẩm', 'đột phá', 'kỳ diệu', 'bất ngờ',
        'không ngờ', 'không tưởng', 'choáng', 'huỷ hoại', 'hủy',
        'xóa sổ', 'cực kỳ', 'vô cùng', 'quá kinh khủng', 'kinh tởm'
    ];
    
    let count = 0;
    const foundWords = [];
    const lowerText = text.toLowerCase();
    
    sensationalWords.forEach(word => {
        const regex = new RegExp(`\\b${word}\\b`, 'gi');
        const matches = lowerText.match(regex);
        if (matches) {
            count += matches.length;
            foundWords.push(word);
        }
    });
    
    const totalWords = tokens.filter(t => !t.isStopWord).length || 1;
    const density = (count / totalWords) * 100;
    
    let penalty = 0;
    if (density > 10) penalty = 20;
    else if (density > 5) penalty = 15;
    else if (density > 2) penalty = 8;
    
    return {
        count,
        density,
        words: foundWords,
        penalty
    };
}

/**
 * Analyze capitalization patterns
 * @param {string} text - Input text
 * @param {Object[]} tokens - Tokenized text
 * @returns {Object} - Analysis results
 */
function analyzeCapitalization(text, tokens) {
    const capsTokens = tokens.filter(t => 
        t.isCapitalized && t.text.length > 2
    );
    
    // Count ALL_CAPS words (all letters uppercase)
    const allCapsCount = tokens.filter(t => 
        /^[A-ZÀÁẢÃẠÈÉẺẼẸÌÍỈĨỊÒÓỎÕỘỜỚỞỠỢÙÚỦŨỤƯỨỰỮỲÝỶỸÞĐ]{2,}$/.test(t.text)
    ).length;
    
    const totalWords = tokens.length || 1;
    const capsPercentage = (capsTokens.length / totalWords) * 100;
    const allCapsPercentage = (allCapsCount / totalWords) * 100;
    
    let penalty = 0;
    if (allCapsPercentage > 30) penalty = 25;  // Severe abuse
    else if (allCapsPercentage > 15) penalty = 15;
    else if (allCapsPercentage > 5) penalty = 8;
    
    return {
        count: allCapsCount,
        percentage: allCapsPercentage,
        words: tokens
            .filter(t => /^[A-ZÀÁẢÃẠÈÉẺẼẸÌÍỈĨỊÒÓỎÕỘỜỚỞỠỢÙÚỦŨỤƯỨỰỮỲÝỶỸÞĐ]{2,}$/.test(t.text))
            .map(t => t.text),
        penalty
    };
}

/**
 * Analyze punctuation patterns (!!!,???, -)
 * @param {string} text - Input text
 * @returns {Object} - Analysis results
 */
function analyzePunctuation(text) {
    const results = {
        score: 0,
        flags: [],
        penalty: 0
    };
    
    // Count consecutive punctuation
    const tripleExclamation = (text.match(/!!!+/g) || []).length;
    const tripleQuestion = (text.match(/\?\?\?+/g) || []).length;
    const tripleDash = (text.match(/---+/g) || []).length;
    
    let abusiveScore = tripleExclamation * 3 + tripleQuestion * 3 + tripleDash * 2;
    
    // Count ellipsis
    const ellipsis = (text.match(/\.{3,}/g) || []).length;
    abusiveScore += ellipsis * 2;
    
    results.score = Math.min(100, abusiveScore);
    
    if (tripleExclamation > 0) {
        results.flags.push(`⚠️ Lạm dụng dấu chấm than: ${tripleExclamation}x "!!!"`);
        results.penalty += tripleExclamation * 5;
    }
    
    if (tripleQuestion > 0) {
        results.flags.push(`⚠️ Lạm dụng dấu hỏi: ${tripleQuestion}x "???"`);
        results.penalty += tripleQuestion * 4;
    }
    
    if (ellipsis > 0) {
        results.flags.push(`⚠️ Sử dụng nhiều dấu chấm lửng: ${ellipsis}x`);
        results.penalty += ellipsis * 3;
    }
    
    results.penalty = Math.min(20, results.penalty);
    return results;
}

/**
 * Analyze emotional language intensity
 * @param {string} text - Input text
 * @param {Object[]} tokens - Tokenized text
 * @returns {Object} - Analysis results
 */
function analyzeEmotionalLanguage(text, tokens) {
    const emotionalWords = {
        // Negative emotions
        'kinh khủng': 5, 'tệ hại': 4, 'ghê tởm': 4, 'thương hại': 3,
        'đau lòng': 3, 'phẫn nộ': 4, 'giận dữ': 3, 'tức giận': 3,
        'buồn': 2, 'tuyệt vọng': 4, 'vô vọng': 4, 'kịch tính': 5,
        
        // Crisis language
        'khủng hoảng': 4, 'nguy hiểm': 3, 'nguy kịch': 4, 'cấp bách': 3,
        'khẩn cấp': 4, 'liên tục': 2, 'liên miên': 2,
        
        // Intensifiers
        'cực kỳ': 3, 'vô cùng': 3, 'trực tiếp': 2, 'hoàn toàn': 2
    };
    
    let totalIntensity = 0;
    let foundWords = [];
    const lowerText = text.toLowerCase();
    
    Object.entries(emotionalWords).forEach(([word, intensity]) => {
        const regex = new RegExp(`\\b${word}\\b`, 'gi');
        const matches = lowerText.match(regex);
        if (matches) {
            totalIntensity += matches.length * intensity;
            foundWords.push(word);
        }
    });
    
    const averageIntensity = tokens.length > 0 
        ? totalIntensity / tokens.length 
        : 0;
    
    let penalty = 0;
    if (averageIntensity > 2) penalty = 12;
    else if (averageIntensity > 1) penalty = 6;
    
    return {
        intensity: Math.min(100, totalIntensity),
        averagePerToken: Math.min(10, averageIntensity),
        words: foundWords,
        flags: averageIntensity > 1 
            ? [`⚠️ Ngôn ngữ mang tính cảm xúc cao: Mức độ ${averageIntensity.toFixed(1)}/10`]
            : [],
        penalty
    };
}

/**
 * Detect manipulation patterns (fear mongering, fake urgency, etc.)
 * @param {string} text - Input text
 * @returns {Object} - Analysis results
 */
function detectManipulationPatterns(text) {
    const results = {
        patterns: [],
        flags: [],
        penalty: 0
    };
    
    const lowerText = text.toLowerCase();
    
    // Fear mongering patterns
    if (/\b(hổn loạn|hoảng loạn|sợ hồn|run sợ|kinh hoàng|dấu (hiệu|vết) nguy hiểm)\b/gi.test(lowerText)) {
        results.patterns.push('fear-mongering');
        results.flags.push('⚠️ Phát hiện ngôn ngữ kích động sợ hãi');
        results.penalty += 8;
    }
    
    // Fake urgency ("đọc ngay", "không thể bỏ qua")
    if (/\b(đọc ngay|không thể bỏ qua|phải xem|không xem là phai|hôm nay thôi)\b/gi.test(lowerText)) {
        results.patterns.push('fake-urgency');
        results.flags.push('⚠️ Tạo cảm giác khẩn cấp giả tạo');
        results.penalty += 7;
    }
    
    // Vague references ("nguồn cho biết", "tin đồn", "nhiều người nói")
    if (/\b(người cho biết|nguồn tin|tin đồn|nhiều người nói|các chuyên gia nói)\b/gi.test(lowerText)) {
        results.patterns.push('vague-sources');
        results.flags.push('⚠️ Sử dụng nguồn không xác định rõ ràng');
        results.penalty += 6;
    }
    
    // Sensational claims with weak evidence
    if (/\b(có thể là|có khả năng|được cho là|dường như)\b.*\b(khủng|tuyệt)\b/gi.test(lowerText)) {
        results.patterns.push('weak-evidence');
        results.flags.push('⚠️ Khẳng định mạnh mẽ với bằng chứng yếu');
        results.penalty += 7;
    }
    
    // Question marks as manipulation
    const questionMarks = (lowerText.match(/\?/g) || []).length;
    if (questionMarks > 5) {
        results.patterns.push('excessive-questions');
        results.flags.push(`⚠️ Lạm dụng dấu hỏi để tạo nghi ngờ: ${questionMarks} dấu hỏi`);
        results.penalty += 5;
    }
    
    return results;
}

/**
 * Highlight suspicious text sections
 * @param {string} text - Input text
 * @param {string[]} redWords - Words to highlight
 * @returns {string} - HTML with highlighted sections
 */
export function highlightSuspiciousText(text, redWords) {
    let highlighted = text;
    
    // Escape special regex characters in redWords
    redWords.forEach(word => {
        const escapedWord = word.replace(/[.*+?^${}()|[\]\\]/g, '\\$&');
        const regex = new RegExp(`\\b(${escapedWord})\\b`, 'gi');
        highlighted = highlighted.replace(
            regex,
            '<span class="highlight-suspicious">$1</span>'
        );
    });
    
    return highlighted;
}

export default {
    analyzeStyle,
    analyzeSensationalWords,
    analyzeCapitalization,
    analyzePunctuation,
    analyzeEmotionalLanguage,
    detectManipulationPatterns,
    highlightSuspiciousText
};
