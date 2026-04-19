/**
 * consensusChecker.js - Verify claims against trusted news sources
 * Uses Google Custom Search API to check factual consistency
 */

/**
 * Consensus Check - Verify text against trusted Vietnamese news sources
 * @param {string} text - Input text to verify
 * @param {Object} config - Configuration with API keys
 * @returns {Promise<Object>} - Consensus results
 */
export async function checkConsensus(text, config = {}) {
    const results = {
        bonus: 0,
        flags: [],
        sources: [],
        confidence: 0,
        verified: false
    };
    
    if (!text || text.length < 20) {
        results.flags.push('ℹ️ Text quá ngắn để kiểm chứng');
        return results;
    }
    
    // Get configuration
    const API_KEY = config.apiKey || localStorage.getItem('googleApiKey');
    const SEARCH_ENGINE_ID = config.searchEngineId || localStorage.getItem('googleSearchEngineId');
    
    if (!API_KEY || !SEARCH_ENGINE_ID) {
        results.flags.push('⚠️ Không cấu hình Google Custom Search API');
        return results;
    }
    
    const trustedDomains = [
        'tuoitre.vn',
        'vnexpress.net',
        'thanhnien.vn',
        'vietnamnet.vn',
        'dantri.com.vn',
        'bbc.com',
        'reuters.com'
    ];
    
    try {
        // Extract key phrases from text
        const keyPhrases = extractKeyPhrases(text);
        
        if (keyPhrases.length === 0) {
            results.flags.push('ℹ️ Không tìm được cụm từ quan trọng để kiểm chứng');
            return results;
        }
        
        // Search for each key phrase
        for (const phrase of keyPhrases.slice(0, 3)) {  // Limit to 3 phrases
            try {
                const searchResults = await searchTrustedSources(
                    phrase,
                    trustedDomains,
                    API_KEY,
                    SEARCH_ENGINE_ID
                );
                
                if (searchResults.length > 0) {
                    const similarityScores = searchResults.map(result => ({
                        ...result,
                        similarity: stringSimilarity(
                            text.substring(0, 200),
                            result.snippet
                        )
                    }));
                    
                    // Find high similarity matches
                    const highSimilarity = similarityScores
                        .filter(s => s.similarity > 0.6)
                        .sort((a, b) => b.similarity - a.similarity);
                    
                    if (highSimilarity.length > 0) {
                        results.verified = true;
                        results.bonus += 25;
                        results.confidence = Math.min(100, 
                            results.confidence + (highSimilarity.length * 20)
                        );
                        results.sources.push(
                            `✓ Xác nhận từ ${highSimilarity[0].source}: ` +
                            `"${highSimilarity[0].title}"`
                        );
                    } else if (searchResults.length > 0) {
                        // Found related reporting but not identical
                        results.bonus += 10;
                        results.sources.push(
                            `ℹ️ Có báo cáo liên quan từ ${searchResults[0].source}`
                        );
                    }
                }
            } catch (error) {
                console.warn(`Lỗi tìm kiếm cụm "${phrase}":`, error.message);
            }
        }
        
        if (results.sources.length === 0) {
            results.flags.push('⚠️ Không tìm thấy xác nhận từ các nguồn tin uy tín');
        }
        
    } catch (error) {
        console.error('Consensus check error:', error);
        results.flags.push('⚠️ Lỗi khi kiểm chứng với các nguồn tin');
    }
    
    return results;
}

/**
 * Extract key phrases from text (180+ character chunks at sentence boundaries)
 * @param {string} text - Input text
 * @returns {string[]} - Array of key phrases
 */
export function extractKeyPhrases(text) {
    // Split by sentences
    const sentences = text
        .split(/[\.\!\?]+/)
        .map(s => s.trim())
        .filter(s => s.length > 10);
    
    if (sentences.length === 0) return [];
    
    const phrases = [];
    
    // Take first 1-2 sentences or important phrases
    if (sentences[0].length > 50) {
        phrases.push(sentences[0].substring(0, Math.min(150, sentences[0].length)));
    }
    if (sentences.length > 1) {
        phrases.push(sentences[1].substring(0, Math.min(150, sentences[1].length)));
    }
    
    // Extract named entities and key terms
    const nameEntityMatch = text.match(/\b([A-ZÀÁẢÃẠÈÉẺẼẸ][a-zàáảãạèéẻẽẹ]+(?:\s+[A-ZÀÁẢÃẠÈÉẺẼẸ][a-zàáảãạèéẻẽẹ]+)*)\b/g);
    if (nameEntityMatch && nameEntityMatch.length > 0) {
        phrases.push(...nameEntityMatch.slice(0, 2));
    }
    
    return [...new Set(phrases)].slice(0, 5);  // Return unique phrases, max 5
}

/**
 * Search trusted news sources
 * @param {string} query - Search query
 * @param {string[]} domains - Trusted domains
 * @param {string} apiKey - Google API key
 * @param {string} searchEngineId - Custom search engine ID
 * @returns {Promise<Object[]>} - Search results
 */
async function searchTrustedSources(query, domains, apiKey, searchEngineId) {
    const results = [];
    
    // Build domain filter (site:domain1.com OR site:domain2.com)
    const domainFilter = domains
        .slice(0, 3)  // Limit to 3 domains for performance
        .map(d => `site:${d}`)
        .join(' OR ');
    
    const searchQuery = `${query} (${domainFilter})`;
    
    try {
        const response = await fetch(
            'https://www.googleapis.com/customsearch/v1?' + 
            `key=${apiKey}&` +
            `cx=${searchEngineId}&` +
            `q=${encodeURIComponent(searchQuery)}&` +
            'num=5'
        );
        
        if (!response.ok) {
            throw new Error(`API error: ${response.status}`);
        }
        
        const data = await response.json();
        
        if (data.items && data.items.length > 0) {
            return data.items.map(item => ({
                title: item.title,
                link: item.link,
                snippet: item.snippet,
                source: extractDomain(item.link)
            }));
        }
        
        return results;
        
    } catch (error) {
        console.warn('Search error:', error.message);
        return results;
    }
}

/**
 * Extract domain from URL
 * @param {string} url - URL to extract domain from
 * @returns {string} - Domain name
 */
function extractDomain(url) {
    try {
        const urlObj = new URL(url);
        return urlObj.hostname.replace('www.', '');
    } catch {
        return url;
    }
}

/**
 * String similarity calculation (Levenshtein-based)
 * @param {string} s1 - First string
 * @param {string} s2 - Second string
 * @returns {number} - Similarity score 0-1
 */
export function stringSimilarity(s1, s2) {
    if (!s1 || !s2) return 0;
    
    const str1 = s1.toLowerCase().trim();
    const str2 = s2.toLowerCase().trim();
    
    // Fast path: exact match
    if (str1 === str2) return 1;
    
    // Calculate Levenshtein distance
    const distance = levenshteinDistance(str1, str2);
    const maxLength = Math.max(str1.length, str2.length);
    
    // Similarity = 1 - (distance / maxLength)
    return Math.max(0, 1 - (distance / maxLength));
}

/**
 * Calculate Levenshtein distance between two strings
 * @param {string} str1 - First string
 * @param {string} str2 - Second string
 * @returns {number} - Edit distance
 */
function levenshteinDistance(str1, str2) {
    const matrix = [];
    
    // Initialize first column
    for (let i = 0; i <= str2.length; i++) {
        matrix[i] = [i];
    }
    
    // Initialize first row
    for (let j = 0; j <= str1.length; j++) {
        matrix[0][j] = j;
    }
    
    // Fill matrix
    for (let i = 1; i <= str2.length; i++) {
        for (let j = 1; j <= str1.length; j++) {
            if (str2.charAt(i - 1) === str1.charAt(j - 1)) {
                matrix[i][j] = matrix[i - 1][j - 1];
            } else {
                matrix[i][j] = Math.min(
                    matrix[i - 1][j - 1] + 1,  // Substitution
                    matrix[i][j - 1] + 1,      // Insertion
                    matrix[i - 1][j] + 1       // Deletion
                );
            }
        }
    }
    
    return matrix[str2.length][str1.length];
}

/**
 * Validate source credibility
 * @param {string} source - Source name/domain
 * @returns {number} - Credibility score 0-100
 */
export function validateSourceCredibility(source) {
    const credibilityScores = {
        'bbc.com': 95,
        'reuters.com': 95,
        'apnews.com': 94,
        'tuoitre.vn': 85,
        'vnexpress.net': 84,
        'thanhnien.vn': 83,
        'vietnamnet.vn': 82,
        'dantri.com.vn': 81
    };
    
    const normalizedSource = source.toLowerCase().replace('www.', '');
    return credibilityScores[normalizedSource] || 60;  // Default to 60 for unknown sources
}

/**
 * Verify claim against multiple sources
 * @param {string} claim - Claim to verify
 * @param {Object[]} sources - Array of sources with credibility
 * @returns {Object} - Verification result
 */
export function verifyClaimAgainstSources(claim, sources = []) {
    if (sources.length === 0) {
        return {
            verified: false,
            confidence: 0,
            message: 'Không đủ nguồn để xác nhận'
        };
    }
    
    const matchingCount = sources.filter(s => 
        stringSimilarity(claim, s.content) > 0.65
    ).length;
    
    const confidence = (matchingCount / sources.length) * 100;
    
    return {
        verified: confidence > 60,
        confidence: Math.round(confidence),
        matchingCount,
        totalSources: sources.length,
        message: matchingCount > 0 
            ? `Xác nhận từ ${matchingCount}/${sources.length} nguồn`
            : 'Không tìm thấy xác nhận từ các nguồn'
    };
}

export default {
    checkConsensus,
    extractKeyPhrases,
    searchTrustedSources,
    stringSimilarity,
    validateSourceCredibility,
    verifyClaimAgainstSources,
    levenshteinDistance,
    extractDomain
};
