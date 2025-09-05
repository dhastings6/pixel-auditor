// Adobe Access Token Validator
// Helps validate and troubleshoot Adobe API credentials
const https = require('https');
const fs = require('fs');

class TokenValidator {
    constructor() {
        this.loadCredentials();
    }
    
    loadCredentials() {
        try {
            const config = JSON.parse(fs.readFileSync('adobe-credentials.json', 'utf8'));
            this.apiKey = config.apiKey;
            this.orgId = config.orgId;
            this.accessToken = config.accessToken;
        } catch (error) {
            console.error('❌ Failed to load credentials:', error.message);
            process.exit(1);
        }
    }
    
    async testEndpoint(endpoint, description) {
        return new Promise((resolve) => {
            console.log(`🧪 Testing ${description}...`);
            
            const options = {
                hostname: 'reactor.adobe.io',
                path: endpoint,
                method: 'GET',
                headers: {
                    'Authorization': `Bearer ${this.accessToken}`,
                    'x-api-key': this.apiKey,
                    'x-gw-ims-org-id': this.orgId,
                    'Accept': 'application/vnd.api+json;revision=1',
                    'Content-Type': 'application/vnd.api+json'
                }
            };
            
            const req = https.request(options, (res) => {
                let data = '';
                
                res.on('data', (chunk) => {
                    data += chunk;
                });
                
                res.on('end', () => {
                    console.log(`   Status: ${res.statusCode} ${res.statusMessage}`);
                    
                    if (res.statusCode === 200) {
                        console.log('   ✅ Success!');
                        try {
                            const parsed = JSON.parse(data);
                            if (parsed.data) {
                                console.log(`   📊 Found ${parsed.data.length} items`);
                            }
                        } catch (e) {
                            console.log('   📊 Response received (not JSON)');
                        }
                    } else if (res.statusCode === 401) {
                        console.log('   ❌ Unauthorized - Token may be expired or invalid');
                    } else if (res.statusCode === 403) {
                        console.log('   ❌ Forbidden - Check API permissions');
                    } else if (res.statusCode === 404) {
                        console.log('   ❌ Not Found - Endpoint may not exist');
                    } else {
                        console.log('   ❌ Error response');
                        if (data.length < 500) {
                            console.log(`   Response: ${data}`);
                        }
                    }
                    
                    resolve({
                        status: res.statusCode,
                        success: res.statusCode === 200,
                        data: data
                    });
                });
            });
            
            req.on('error', (error) => {
                console.log(`   ❌ Network error: ${error.message}`);
                resolve({ status: 0, success: false, error: error.message });
            });
            
            req.setTimeout(10000, () => {
                req.abort();
                console.log('   ❌ Request timeout');
                resolve({ status: 0, success: false, error: 'timeout' });
            });
            
            req.end();
        });
    }
    
    decodeJWT(token) {
        try {
            const parts = token.split('.');
            if (parts.length !== 3) {
                return null;
            }
            
            const payload = JSON.parse(Buffer.from(parts[1], 'base64').toString());
            return payload;
        } catch (error) {
            return null;
        }
    }
    
    async validateCredentials() {
        console.log('🔍 ADOBE API CREDENTIALS VALIDATION\n');
        
        // Check credential format
        console.log('📋 Credential Check:');
        console.log(`   API Key: ${this.apiKey ? '✅ Present' : '❌ Missing'} (${this.apiKey ? this.apiKey.substring(0, 8) + '...' : 'N/A'})`);
        console.log(`   Org ID: ${this.orgId ? '✅ Present' : '❌ Missing'} (${this.orgId ? this.orgId.substring(0, 8) + '...' : 'N/A'})`);
        console.log(`   Access Token: ${this.accessToken ? '✅ Present' : '❌ Missing'} (${this.accessToken ? this.accessToken.substring(0, 20) + '...' : 'N/A'})`);
        
        // Decode and check token expiration
        if (this.accessToken) {
            console.log('\n🕒 Token Analysis:');
            const decoded = this.decodeJWT(this.accessToken);
            if (decoded) {
                const now = Math.floor(Date.now() / 1000);
                const expiresAt = decoded.created_at ? parseInt(decoded.created_at) + parseInt(decoded.expires_in) : null;
                
                console.log(`   Client ID: ${decoded.client_id || 'Not found'}`);
                console.log(`   User ID: ${decoded.user_id || 'Not found'}`);
                console.log(`   Created: ${decoded.created_at ? new Date(parseInt(decoded.created_at) * 1000).toLocaleString() : 'Unknown'}`);
                
                if (expiresAt) {
                    const timeLeft = expiresAt - now;
                    if (timeLeft > 0) {
                        const hoursLeft = Math.floor(timeLeft / 3600);
                        const minutesLeft = Math.floor((timeLeft % 3600) / 60);
                        console.log(`   Expires: ${new Date(expiresAt * 1000).toLocaleString()}`);
                        console.log(`   Time Left: ${hoursLeft}h ${minutesLeft}m ✅`);
                    } else {
                        console.log(`   Status: ❌ EXPIRED (${Math.abs(Math.floor(timeLeft / 3600))} hours ago)`);
                        console.log(`   📝 You need to generate a new access token`);
                    }
                }
            } else {
                console.log('   ❌ Could not decode token');
            }
        }
        
        console.log('\n🧪 API Endpoint Tests:');
        
        // Test different endpoints
        const tests = [
            { endpoint: '/companies', description: 'Companies endpoint' },
            { endpoint: '/properties', description: 'Properties endpoint' }
        ];
        
        const results = [];
        for (const test of tests) {
            const result = await this.testEndpoint(test.endpoint, test.description);
            results.push({ ...test, ...result });
            
            // Small delay between tests
            await new Promise(resolve => setTimeout(resolve, 500));
        }
        
        console.log('\n📊 VALIDATION SUMMARY:');
        const successfulTests = results.filter(r => r.success).length;
        console.log(`   Successful API calls: ${successfulTests}/${results.length}`);
        
        if (successfulTests === 0) {
            console.log('\n💡 TROUBLESHOOTING STEPS:');
            console.log('1. 🔄 Generate a new access token (they expire every 24 hours)');
            console.log('2. 🔑 Verify API key and Org ID are correct');
            console.log('3. 🛡️  Check that your Adobe project has Experience Platform Launch API enabled');
            console.log('4. 👥 Ensure your user has proper permissions for Tags/Launch');
            console.log('5. 🌐 Visit Adobe Developer Console: https://developer.adobe.com/console');
        } else {
            console.log('\n✅ Credentials are working! You can now run the data element analysis.');
        }
        
        return successfulTests > 0;
    }
}

// Command line interface
if (require.main === module) {
    const validator = new TokenValidator();
    validator.validateCredentials();
}

module.exports = TokenValidator;
