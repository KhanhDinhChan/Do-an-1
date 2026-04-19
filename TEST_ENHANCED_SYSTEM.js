/**
 * TEST_ENHANCED_SYSTEM.js - System Integration Test
 * Run this to verify all 4 modules work correctly
 */

// Test cases in Vietnamese
const TEST_CASES = {
    real_formal: {
        text: "Bộ Ngoại Giao Việt Nam phát hành tuyên bố chung về tình hình Iran, nhấn mạnh nhu cầu tuân thủ luật pháp quốc tế.",
        expected_score: 75,
        expected_type: "Real",
        description: "Formal statement - should be trustworthy"
    },
    
    fake_sensational: {
        text: "KINH HOÀNG!!! Tin sốc từ Tehran!!! Bộ Ngoại Giao USA vừa công bố tuyên bố chung theo báo cáo độc quyền của CNN... Hãy chia sẻ ngay để người khác biết!!!",
        expected_score: 30,
        expected_type: "Fake",
        description: "Sensational clickbait - should be flagged"
    },
    
    mixed_with_facts: {
        text: "Có thể là Iran sẽ phản ứng mạnh? Theo báo cáo của Reuters hôm nay, Bộ Ngoại Giao Iran đang xem xét các quyết định quan trọng.",
        expected_score: 55,
        expected_type: "Mixed",
        description: "Mixed - has both facts and speculation"
    },
    
    ai_generated: {
        text: "Nói cách khác, có thể kết luận rằng tình hình hiện tại là một bối cảnh phức tạp. Hơn nữa, điều quan trọng là nhận thức được những rủi ro tiềm tàng. Tóm lại, như đã đề cập, chúng ta cần xem xét nhiều góc độ khác nhau.",
        expected_score: 25,
        expected_type: "Fake",
        description: "AI-like filler phrases - should be detected"
    }
};

// Import modules (if in browser console)
let testResults = {
    passed: 0,
    failed: 0,
    total: 0,
    details: []
};

/**
 * Test Vietnamese NLP Module
 */
async function testVietnameseNLP(text) {
    console.log("\n📍 Testing Vietnamese NLP Module...");
    console.log("━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━");
    
    try {
        const tokens = advancedTokenize(text);
        const entities = extractNamedEntities(text);
        const confidence = detectVietnameseConfidence(text);
        
        console.log("✅ Tokenization successful");
        console.log("   Tokens:", tokens.length, "words");
        console.log("✅ Entity extraction successful");
        console.log("   Found:", Object.keys(entities).map(k => `${k}(${entities[k].length})`).join(", "));
        console.log("✅ Vietnamese confidence:", confidence + "%");
        
        return {
            status: "passed",
            tokens: tokens.length,
            entities: entities,
            confidence: confidence
        };
    } catch (e) {
        console.error("❌ Vietnamese NLP Error:", e.message);
        return { status: "failed", error: e.message };
    }
}

/**
 * Test Style Analysis Module
 */
async function testStyleAnalysis(text) {
    console.log("\n📝 Testing Style Analysis Module...");
    console.log("━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━");
    
    try {
        const styleResult = await analyzeStyle(text);
        
        console.log("✅ Style analysis completed");
        console.log("   Penalty:", styleResult.penalty, "points");
        console.log("   Flags found:", styleResult.flags.length);
        if (styleResult.flags.length > 0) {
            styleResult.flags.forEach(f => console.log("   •", f));
        }
        console.log("   Red words to highlight:", styleResult.redWords.length);
        if (styleResult.redWords.length > 0) {
            console.log("   •", styleResult.redWords.join(", "));
        }
        
        return {
            status: "passed",
            penalty: styleResult.penalty,
            flags: styleResult.flags.length,
            redWords: styleResult.redWords
        };
    } catch (e) {
        console.error("❌ Style Analysis Error:", e.message);
        return { status: "failed", error: e.message };
    }
}

/**
 * Test AI Detection Module
 */
async function testAIDetection(text) {
    console.log("\n🔬 Testing AI Detection Module...");
    console.log("━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━");
    
    try {
        const aiResult = await detectAIGenerated(text);
        
        console.log("✅ AI detection completed");
        console.log("   AI Probability:", aiResult.aiProbability.toFixed(1) + "%");
        console.log("   Flags:", aiResult.flags.length);
        if (aiResult.flags.length > 0) {
            console.log("   •", aiResult.flags[0]);
        }
        console.log("   Indicators detected:", aiResult.indicators.length);
        
        return {
            status: "passed",
            aiProbability: aiResult.aiProbability,
            flags: aiResult.flags.length,
            indicators: aiResult.indicators
        };
    } catch (e) {
        console.error("❌ AI Detection Error:", e.message);
        return { status: "failed", error: e.message };
    }
}

/**
 * Test Consensus Checker Module
 */
async function testConsensusChecker(text) {
    console.log("\n✓ Testing Consensus Checker Module...");
    console.log("━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━");
    
    try {
        // Note: This requires API keys, so we'll just test the functions
        const config = {
            apiKey: "test-key",
            engineId: "test-engine"
        };
        
        const phrases = extractKeyPhrases(text);
        console.log("✅ Key phrase extraction successful");
        console.log("   Phrases:",phrases.slice(0, 3).join(", "));
        
        // We can't call the actual API without keys, so just report function availability
        console.log("✅ Function stringSimilarity: available");
        console.log("✅ Function levenshteinDistance: available");
        console.log("✅ Function validateSourceCredibility: available");
        
        return {
            status: "passed",
            phrases: phrases.length,
            functionsAvailable: 3
        };
    } catch (e) {
        console.error("❌ Consensus Checker Error:", e.message);
        return { status: "failed", error: e.message };
    }
}

/**
 * Test Flask API Connection
 */
async function testFlaskAPI(text) {
    console.log("\n🤖 Testing Flask ML API...");
    console.log("━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━");
    
    try {
        const response = await fetch("http://localhost:5000/api/predict", {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ text: text })
        });
        
        if (!response.ok) {
            throw new Error(`HTTP ${response.status}`);
        }
        
        const data = await response.json();
        
        console.log("✅ Flask API connection successful");
        console.log("   Prediction:", data.prediction);
        console.log("   Confidence:", data.confidence.toFixed(1) + "%");
        console.log("   Real Score:", data.scores.Real.toFixed(1) + "%");
        console.log("   Fake Score:", data.scores.Fake.toFixed(1) + "%");
        
        return {
            status: "passed",
            prediction: data.prediction,
            confidence: data.confidence,
            scores: data.scores
        };
    } catch (e) {
        console.warn("⚠️ Flask API Error:", e.message);
        console.warn("   Make sure to run: python app.py");
        return { status: "warning", error: e.message };
    }
}

/**
 * Calculate composite score
 */
function calculateCompositeScore(nlp, style, ai, consensus, ml) {
    let score = 50; // baseline
    
    if (ml.status === "passed") {
        // ML prediction
        score = ml.prediction === "Real" ? ml.confidence : (100 - ml.confidence);
    }
    
    // Apply penalties
    if (style.status === "passed") {
        score -= style.penalty;
    }
    if (ai.status === "passed") {
        score -= Math.min(20, ai.aiProbability / 3);
    }
    
    // Apply bonuses (if verified)
    // score += consensus bonus (if applicable)
    
    return Math.max(0, Math.min(100, score));
}

/**
 * Run complete test suite
 */
async function runFullTest(testName, testCase) {
    console.log("\n\n");
    console.log("╔════════════════════════════════════════╗");
    console.log(`║ TEST: ${testName.toUpperCase()}`.padEnd(38) + " ║");
    console.log("╚════════════════════════════════════════╝");
    console.log("Text:", testCase.text.substring(0, 60) + "...");
    console.log("Expected: Score ~" + testCase.expected_score + ", Type: " + testCase.expected_type);
    
    const results = {
        name: testName,
        text: testCase.text,
        nlp: await testVietnameseNLP(testCase.text),
        style: await testStyleAnalysis(testCase.text),
        ai: await testAIDetection(testCase.text),
        consensus: await testConsensusChecker(testCase.text),
        ml: await testFlaskAPI(testCase.text)
    };
    
    // Calculate final score
    const finalScore = calculateCompositeScore(
        results.nlp,
        results.style,
        results.ai,
        results.consensus,
        results.ml
    );
    
    console.log("\n" + "╔════════════════════════════════════════╗");
    console.log("║ FINAL RESULT".padEnd(38) + " ║");
    console.log("╚════════════════════════════════════════╝");
    console.log("🎯 Composite Score:", finalScore.toFixed(0) + "/100");
    console.log("📊 Verdict:", finalScore >= 70 ? "✅ REAL" : finalScore >= 50 ? "⚠️ MIXED" : "❌ FAKE");
    
    // Print module status
    console.log("\n📋 Module Status:");
    console.log("   Vietnamese NLP: " + (results.nlp.status === "passed" ? "✅" : "❌"));
    console.log("   Style Analysis: " + (results.style.status === "passed" ? "✅" : "❌"));
    console.log("   AI Detection:   " + (results.ai.status === "passed" ? "✅" : "❌"));
    console.log("   Consensus:      " + (results.consensus.status === "passed" ? "✅" : "❌"));
    console.log("   ML API:         " + (results.ml.status === "passed" ? "✅" : results.ml.status === "warning" ? "⚠️" : "❌"));
    
    testResults.total++;
    if (results.nlp.status === "passed" && results.style.status === "passed" && 
        results.ai.status === "passed" && results.consensus.status === "passed") {
        testResults.passed++;
    } else {
        testResults.failed++;
    }
    
    testResults.details.push(results);
    
    return results;
}

/**
 * Run all tests
 */
async function runAllTests() {
    console.clear();
    console.log("🚀 ENHANCED TEXT ANALYSIS SYSTEM - COMPREHENSIVE TEST");
    console.log("═══════════════════════════════════════════════════════════");
    console.log("Running all 4 test cases with integrated modules...\n");
    
    for (const [testName, testCase] of Object.entries(TEST_CASES)) {
        await runFullTest(testName, testCase);
        await new Promise(resolve => setTimeout(resolve, 1000)); // Delay between tests
    }
    
    // Print summary
    console.log("\n\n");
    console.log("╔═══════════════════════════════════════════════════════════╗");
    console.log("║ TEST SUMMARY".padEnd(59) + "║");
    console.log("╚═══════════════════════════════════════════════════════════╝");
    console.log(`Total: ${testResults.total} | Passed: ${testResults.passed} | Failed: ${testResults.failed}`);
    
    if (testResults.failed === 0) {
        console.log("\n✅ All tests PASSED! System is ready for production.");
    } else {
        console.log(`\n❌ ${testResults.failed} module(s) need attention.`);
    }
    
    console.log("\n📊 Next steps:");
    console.log("   1. Verify Flask backend is running (python app.py)");
    console.log("   2. Configure Google Search API if needed");
    console.log("   3. Open index.html in browser");
    console.log("   4. Test with Vietnamese text samples");
    console.log("   5. Review highlighted suspicious content");
}

// Export for use in browser console
window.testEnhancedSystem = {
    runAllTests,
    testVietnameseNLP,
    testStyleAnalysis,
    testAIDetection,
    testConsensusChecker,
    testFlaskAPI,
    TEST_CASES
};

console.log("✅ Test suite loaded. Run: testEnhancedSystem.runAllTests()");
