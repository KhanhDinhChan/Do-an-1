/**
 * vietnameseNLP.js - Vietnamese Natural Language Processing Module
 * Handles Vietnamese text tokenization, normalization, and analysis
 */

/**
 * Vietnamese Tokenizer - Split text into words while preserving Vietnamese characters
 * @param {string} text - Input Vietnamese text
 * @returns {string[]} - Array of tokens
 */
export function tokenizeVietnamese(text) {
    if (!text) return [];
    
    // Normalize Vietnamese diacritics and remove extra spaces
    const normalized = text
        .normalize('NFD')
        .trim()
        .toLowerCase();
    
    // Vietnamese tokenization: split by spaces and punctuation
    // Preserve Vietnamese words with diacritics
    const tokens = normalized
        .replace(/[^\w\séàáảãạèéẻẽẹìíỉĩịòóỏõộờớởỡợùúủũụưứựữỳýỷỹþđ]/g, ' ')
        .split(/\s+/)
        .filter(token => token.length > 0);
    
    return tokens;
}

/**
 * Advanced Tokenization with POS tagging hints
 * @param {string} text - Input Vietnamese text
 * @returns {Object[]} - Array of token objects with metadata
 */
export function advancedTokenize(text) {
    const tokens = tokenizeVietnamese(text);
    
    return tokens.map((token, index) => ({
        text: token,
        index: index,
        length: token.length,
        isSensational: isSensationalWord(token),
        isStopWord: isVietnameseStopWord(token),
        isCapitalized: /^[A-ZÀÁẢÃẠÈÉẺẼẸÌÍỈĨỊÒÓỎÕỘỜỚỞỠỢÙÚỦŨỤƯỨỰỮỲÝỶỸÞĐ]/.test(token)
    }));
}

/**
 * Check if word is a sensational keyword
 * @param {string} word - Word to check
 * @returns {boolean}
 */
function isSensationalWord(word) {
    const sensationalWords = [
        'sốc', 'kinh hoàng', 'khẩn cấp', 'bí mật', 'động trời', 
        'nguy kịch', 'hiếm gặp', 'chết người', 'thảm họa', 'tươi',
        'phỏng', 'sốt', 'lô', 'siêu phẩm', 'đột phá', 'kỳ diệu',
        'bất ngờ', 'không ngờ', 'không tưởng', 'thật không thể',
        'cắt', 'đin', 'choáng', 'huỷ hoại', 'hủy', 'xóa sổ'
    ];
    
    return sensationalWords.some(sensational => 
        word.includes(sensational) || sensational.includes(word)
    );
}

/**
 * Vietnamese stop words (common words to filter)
 * @param {string} word - Word to check
 * @returns {boolean}
 */
function isVietnameseStopWord(word) {
    const stopWords = new Set([
        'và', 'hoặc', 'nhưng', 'mà', 'vì', 'đối', 'với', 'từ', 'đến',
        'là', 'của', 'trong', 'trên', 'dưới', 'ngoài', 'bên', 'cạnh',
        'theo', 'qua', 'cùng', 'giữa', 'hay', 'hay', 'sao', 'ai',
        'gì', 'nào', 'này', 'kia', 'đó', 'đấy', 'được', 'bị', 'có',
        'làm', 'cho', 'để', 'mang', 'mấy', 'bao'
    ]);
    
    return stopWords.has(word);
}

/**
 * Remove Vietnamese diacritics for comparison
 * @param {string} text - Text with diacritics
 * @returns {string} - Text without diacritics
 */
export function removeDiacritics(text) {
    return text
        .normalize('NFD')
        .replace(/[\u0300-\u036f]/g, '')
        .toLowerCase();
}

/**
 * Detect Vietnamese text language confidence
 * @param {string} text - Input text
 * @returns {number} - Confidence score (0-100)
 */
export function detectVietnameseConfidence(text) {
    const vietnameseChars = /[àáảãạèéẻẽẹìíỉĩịòóỏõộờớởỡợùúủũụưứựữỳýỷỹþđ]/gi;
    const matches = text.match(vietnameseChars) || [];
    const words = text.split(/\s+/);
    
    if (words.length === 0) return 0;
    
    const charDensity = (matches.length / text.length) * 100;
    const wordCount = words.length;
    
    // Vietnamese text typically has 20-50% diacritics and word-based structure
    if (charDensity > 10 && wordCount > 3) {
        return Math.min(100, charDensity * 2);
    }
    
    return charDensity;
}

/**
 * Normalize Vietnamese text
 * @param {string} text - Text to normalize
 * @returns {string} - Normalized text
 */
export function normalizeVietnamese(text) {
    return text
        .normalize('NFD')  // Decompose accented characters
        .normalize('NFC')  // Recompose them properly
        .trim()
        .replace(/\s+/g, ' ');  // Remove extra whitespace
}

/**
 * Extract Vietnamese named entities (simple pattern matching)
 * @param {string} text - Input text
 * @returns {Object} - Named entities found
 */
export function extractNamedEntities(text) {
    const entities = {
        locations: [],
        organizations: [],
        persons: [],
        numbers: []
    };
    
    // Vietnamese locations pattern (cities, provinces)
    const locationPatterns = /(?:thành phố|tỉnh|huyện|quận)\s+([A-Za-zàáảãạèéẻẽẹìíỉĩịòóỏõộờớởỡợùúủũụưứựữỳýỷỹþđ\s]+)/gi;
    let match;
    while ((match = locationPatterns.exec(text)) !== null) {
        entities.locations.push(match[1].trim());
    }
    
    // Organizations (companies, government)
    const orgPatterns = /(?:công ty|bộ|viện|trường|cơ quan)\s+([A-Za-zàáảãạèéẻẽẹìíỉĩịòóỏõộờớởỡợùúủũụưứựữỳýỷỹþđ\s]+)/gi;
    while ((match = orgPatterns.exec(text)) !== null) {
        entities.organizations.push(match[1].trim());
    }
    
    // Numbers
    const numberPatterns = /\b\d+(?:,\d{3})*(?:\.\d+)?\b/g;
    entities.numbers = text.match(numberPatterns) || [];
    
    return entities;
}

export default {
    tokenizeVietnamese,
    advancedTokenize,
    isSensationalWord,
    isVietnameseStopWord,
    removeDiacritics,
    detectVietnameseConfidence,
    normalizeVietnamese,
    extractNamedEntities
};
