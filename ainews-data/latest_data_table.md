# AINews — आख़िरी डेटा टेबल

बनी: 2026-11-30 09:20 UTC

ये टेबल सिर्फ़ लोकल verify की गई फ़ाइलों से बनती है। कोई अनुमान या नकली संख्या नहीं।

## रन स्नैपशॉट

| मेट्रिक | संख्या |
|---|---:|
| ताज़ा खबरें (manifest) | 100 |
| prompts/images (manifest) | 200 |
| कुल track की गई images | 200 |
| verify Catbox URLs | 200 |
| pending / invalid | 0 |
| अभी unused (ready to pick) | 199 |
| 1 बार इस्तेमाल | 1 |
| 2 बार इस्तेमाल | 0 |
| 3 बार इस्तेमाल | 0 |
| 4+ बार इस्तेमाल | 0 |
| पिछले upload में नए URLs | 100 |
| पिछले 24 घंटे में usage | 1 |
| अनुमानित बचा हुआ स्टॉक | 199.0 दिन |
| कुल generation/upload runs | 7 |
| editorial pool entries (कुल) | 771 |
| उपयोगी verify pool images | 200 |
| बिना verify flag वाले Catbox URLs | 483 |
| खराब/placeholder Catbox URLs | 70 |
| बिना http URL वाली entries | 18 |
| editorial_catbox_urls.txt लाइनें | 445 |
| GitHub में track image फ़ाइलें | 186 |
| world_ai_images_uploaded tracker | 200 |

## कैटेगरी वाइज़ verify URLs

| कैटेगरी | URLs | हिस्सा |
|---|---:|---:|
| FRONTIER LLMS | 32 | 16.0% |
| JOBS & CAREERS | 28 | 14.0% |
| BUSINESS & FINANCE | 24 | 12.0% |
| WORLD & GEOPOLITICS | 22 | 11.0% |
| AI DATACENTERS | 10 | 5.0% |
| BIOTECH & AI HEALTH | 10 | 5.0% |
| EDUCATION & EDTECH AI | 10 | 5.0% |
| AGENTS & CODING | 6 | 3.0% |
| AI ETHICS & SAFETY | 6 | 3.0% |
| LEGAL & COMPLIANCE AI | 6 | 3.0% |
| REAL-WORLD IMPACT | 6 | 3.0% |
| FINTECH & TRADING AI | 4 | 2.0% |
| OCEAN & MARINE AI | 4 | 2.0% |
| ROBOTICS | 4 | 2.0% |
| SCIENTIFIC DISCOVERY | 4 | 2.0% |
| SILICON & GPUS | 4 | 2.0% |
| WEARABLES & BCI | 4 | 2.0% |
| DEFENSE & AI | 2 | 1.0% |
| GAMING & SIMULATION AI | 2 | 1.0% |
| INSURANCE & RISK AI | 2 | 1.0% |
| JOURNALISM & PUBLISHING | 2 | 1.0% |
| OPEN SOURCE | 2 | 1.0% |
| QUANTUM COMPUTING | 2 | 1.0% |
| RETAIL & ECOMMERCE AI | 2 | 1.0% |
| SUPPLY CHAIN & LOGISTICS | 2 | 1.0% |

## फ़ाइलें

- स्रोत: `ainews_image_summary.json`, `ainews_image_manifest.json`, `world_ai_images_uploaded.json`, `ai_editorial_pool.json`
- ये फ़ाइल हर `/AINews` रन के `summary` चरण के बाद दोबारा बनी है।
- GitHub पर असली image फ़ाइलें अलग हैं; Catbox URLs CDN पर रहते हैं और उनकी गिनती ऊपर अलग दिखाई गई है।
