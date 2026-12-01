# AINews — आख़िरी डेटा टेबल

बनी: 2026-12-01 15:37 UTC

ये टेबल सिर्फ़ लोकल verify की गई फ़ाइलों से बनती है। कोई अनुमान या नकली संख्या नहीं।

## मुख्य सारांश (verify)

| मेट्रिक | संख्या |
|---|---:|
| आख़िरी fresh रन में बनीं images / आख़िरी upload रन में नए URLs | 100 / 99 |
| अभी unused — पूरा verify pool | 746 |
| पूरा verify pool, 1 image/1 न्यूज़ (24/दिन) | 31.1 दिन |
| 1 बार इस्तेमाल | 96 |
| 2 बार इस्तेमाल | 4 |
| 3 बार इस्तेमाल | 1 |
| 4+ बार इस्तेमाल | 0 |
| कुल इस्तेमाल हुईं | 101 |
| कुल images (verify) | 847 |

## अन्य verify विवरण

| मेट्रिक | संख्या |
|---|---:|
| कुल verify pool images | 847 |
| इसमें fresh-news manifest images | 400 |
| अभी unused — fresh-news rotation | 371 |
| पूरा verify pool, 2 images/न्यूज़ (48/दिन) | 15.5 दिन |
| सिर्फ़ fresh-news rotation, 1 image/न्यूज़ (24/दिन) | 15.5 दिन |
| सिर्फ़ fresh-news rotation, 2 images/न्यूज़ (48/दिन) | 7.7 दिन |
| ताज़ा खबरें (manifest) | 200 |
| prompts/images (manifest) | 400 |
| verify Catbox URLs (manifest) | 400 |
| pending / invalid | 0 |
| कुल generation/upload runs | 12 |
| editorial pool entries (कुल) | 1067 |
| बिना verify flag वाले Catbox URLs | 74 |
| खराब/placeholder Catbox URLs | 128 |
| बिना http URL वाली entries | 18 |
| editorial_catbox_urls.txt लाइनें | 445 |
| GitHub में track image फ़ाइलें | 217 |
| world_ai_images_uploaded tracker | 400 |

नोट: पिछले 24 घंटे में वास्तविक usage (summary) 21 है; मुख्य सारांश परेश के तय किए 24 न्यूज़/दिन पर आधारित है।

## कैटेगरी वाइज़ verify URLs (पूरा pool)

| कैटेगरी | URLs | हिस्सा |
|---|---:|---:|
| FRONTIER LLMS | 215 | 25.4% |
| ROBOTICS | 133 | 15.7% |
| SILICON & GPUS | 85 | 10.0% |
| AI INFRASTRUCTURE | 59 | 7.0% |
| JOBS & CAREERS | 48 | 5.7% |
| AGENTS & CODING | 44 | 5.2% |
| BUSINESS & FINANCE | 44 | 5.2% |
| WORLD & GEOPOLITICS | 38 | 4.5% |
| AI DATACENTERS | 22 | 2.6% |
| BIOTECH & AI HEALTH | 18 | 2.1% |
| REAL-WORLD IMPACT | 16 | 1.9% |
| QUANTUM & SCIENCE | 14 | 1.7% |
| FINTECH & TRADING AI | 12 | 1.4% |
| CYBERSECURITY & AI | 10 | 1.2% |
| EDUCATION & EDTECH AI | 10 | 1.2% |
| WEARABLES & BCI | 10 | 1.2% |
| AI ETHICS & SAFETY | 8 | 0.9% |
| OCEAN & MARINE AI | 8 | 0.9% |
| SUPPLY CHAIN & LOGISTICS | 8 | 0.9% |
| LEGAL & COMPLIANCE AI | 6 | 0.7% |
| DEFENSE & AI | 5 | 0.6% |
| MANUFACTURING & INDUSTRY 4.0 | 4 | 0.5% |
| QUANTUM COMPUTING | 4 | 0.5% |
| SCIENTIFIC DISCOVERY | 4 | 0.5% |
| AGRICULTURE & AGRITECH AI | 2 | 0.2% |
| GAMING & SIMULATION AI | 2 | 0.2% |
| INSURANCE & RISK AI | 2 | 0.2% |
| JOURNALISM & PUBLISHING | 2 | 0.2% |
| OPEN SOURCE | 2 | 0.2% |
| REAL ESTATE & PROPTECH | 2 | 0.2% |
| RETAIL & ECOMMERCE AI | 2 | 0.2% |
| SMART CITIES & IOT | 2 | 0.2% |
| SPACE & SATELLITE AI | 2 | 0.2% |
| SYNTHETIC DATA | 2 | 0.2% |
| VOICE & SPEECH AI | 2 | 0.2% |

## फ़ाइलें

- स्रोत: `ainews_image_summary.json`, `ainews_image_manifest.json`, `world_ai_images_uploaded.json`, `ai_editorial_pool.json`
- यह फ़ाइल हर `/AINews` रन के `summary` चरण के बाद दोबारा बनी है।
- usage के आँकड़े सिर्फ़ `url_verified=true` वाली entries से गिने जाते हैं; dormant/खराब URLs शामिल नहीं।
- GitHub पर असली image फ़ाइलें अलग हैं; Catbox URLs CDN पर रहते हैं और उनकी गिनती ऊपर अलग दिखाई गई है।
