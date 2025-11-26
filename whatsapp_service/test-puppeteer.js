console.log('🧪 Testing Puppeteer...');

const puppeteer = require('puppeteer');

(async () => {
    try {
        console.log('⏳ Launching browser...');
        const browser = await puppeteer.launch({
            headless: true,
            args: ['--no-sandbox', '--disable-setuid-sandbox']
        });
        
        console.log('✅ Browser launched successfully!');
        
        const page = await browser.newPage();
        await page.goto('https://www.google.com');
        
        console.log('✅ Page loaded successfully!');
        console.log('✅ Puppeteer is working correctly!');
        
        await browser.close();
        console.log('✅ Test completed successfully!');
        process.exit(0);
    } catch (error) {
        console.error('❌ Error:', error.message);
        console.error('❌ Puppeteer test failed!');
        process.exit(1);
    }
})();
