# AINews — आख़िरी डेटा टेबल

बनी: 2026-11-30 11:56 UTC

ये टेबल सिर्फ़ लोकल verify की गई फ़ाइलों से बनती है। कोई अनुमान या नकली संख्या नहीं।

## मुख्य सारांश (verify)

| मेट्रिक | संख्या |
|---|---:|
| आख़िरी fresh रन में बनीं images / आख़िरी upload रन में नए URLs | 100 / 100 |
| अभी unused — पूरा verify pool | 671 |
| पूरा verify pool, 1 image/1 न्यूज़ (24/दिन) | 28.0 दिन |
| 1 बार इस्तेमाल | 71 |
| 2 बार इस्तेमाल | 4 |
| 3 बार इस्तेमाल | 1 |
| 4+ बार इस्तेमाल | 0 |
| कुल इस्तेमाल हुईं | 76 |
| कुल images (verify) | 747 |

## अन्य verify विवरण

| मेट्रिक | संख्या |
|---|---:|
| कुल verify pool images | 747 |
| इसमें fresh-news manifest images | 300 |
| अभी unused — fresh-news rotation | 296 |
| पूरा verify pool, 2 images/न्यूज़ (48/दिन) | 14.0 दिन |
| सिर्फ़ fresh-news rotation, 1 image/न्यूज़ (24/दिन) | 12.3 दिन |
| सिर्फ़ fresh-news rotation, 2 images/न्यूज़ (48/दिन) | 6.2 दिन |
| ताज़ा खबरें (manifest) | 150 |
| prompts/images (manifest) | 300 |
| verify Catbox URLs (manifest) | 300 |
| pending / invalid | 0 |
| कुल generation/upload runs | 9 |
| editorial pool entries (कुल) | 871 |
| बिना verify flag वाले Catbox URLs | 42 |
| खराब/placeholder Catbox URLs | 64 |
| बिना http URL वाली entries | 18 |
| editorial_catbox_urls.txt लाइनें | 445 |
| GitHub में track image फ़ाइलें | 188 |
| world_ai_images_uploaded tracker | 300 |

नोट: पिछले 24 घंटे में वास्तविक usage (summary) 4 है; मुख्य सारांश परेश के तय किए 24 न्यूज़/दिन पर आधारित है।

## कैटेगरी वाइज़ verify URLs (पूरा pool)

| कैटेगरी | URLs | हिस्सा |
|---|---:|---:|
| FRONTIER LLMS | 205 | 27.4% |
| ROBOTICS | 127 | 17.0% |
| SILICON & GPUS | 75 | 10.0% |
| AI INFRASTRUCTURE | 59 | 7.9% |
| JOBS & CAREERS | 38 | 5.1% |
| AGENTS & CODING | 34 | 4.6% |
| BUSINESS & FINANCE | 34 | 4.6% |
| WORLD & GEOPOLITICS | 28 | 3.7% |
| AI DATACENTERS | 16 | 2.1% |
| BIOTECH & AI HEALTH | 16 | 2.1% |
| QUANTUM & SCIENCE | 14 | 1.9% |
| FINTECH & TRADING AI | 12 | 1.6% |
| REAL-WORLD IMPACT | 12 | 1.6% |
| EDUCATION & EDTECH AI | 10 | 1.3% |
| CYBERSECURITY & AI | 8 | 1.1% |
| WEARABLES & BCI | 8 | 1.1% |
| AI ETHICS & SAFETY | 6 | 0.8% |
| LEGAL & COMPLIANCE AI | 6 | 0.8% |
| OCEAN & MARINE AI | 6 | 0.8% |
| SUPPLY CHAIN & LOGISTICS | 6 | 0.8% |
| QUANTUM COMPUTING | 4 | 0.5% |
| SCIENTIFIC DISCOVERY | 4 | 0.5% |
| DEFENSE & AI | 3 | 0.4% |
| GAMING & SIMULATION AI | 2 | 0.3% |
| INSURANCE & RISK AI | 2 | 0.3% |
| JOURNALISM & PUBLISHING | 2 | 0.3% |
| MANUFACTURING & INDUSTRY 4.0 | 2 | 0.3% |
| OPEN SOURCE | 2 | 0.3% |
| RETAIL & ECOMMERCE AI | 2 | 0.3% |
| SMART CITIES & IOT | 2 | 0.3% |
| VOICE & SPEECH AI | 2 | 0.3% |

## फ़ाइलें

- स्रोत: `ainews_image_summary.json`, `ainews_image_manifest.json`, `world_ai_images_uploaded.json`, `ai_editorial_pool.json`
- यह फ़ाइल हर `/AINews` रन के `summary` चरण के बाद दोबारा बनी है।
- usage के आँकड़े सिर्फ़ `url_verified=true` वाली entries से गिने जाते हैं; dormant/खराब URLs शामिल नहीं।
- GitHub पर असली image फ़ाइलें अलग हैं; Catbox URLs CDN पर रहते हैं और उनकी गिनती ऊपर अलग दिखाई गई है।
