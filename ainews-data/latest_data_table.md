# AINews — आख़िरी डेटा टेबल

बनी: 2026-11-30 10:45 UTC

ये टेबल सिर्फ़ लोकल verify की गई फ़ाइलों से बनती है। कोई अनुमान या नकली संख्या नहीं।

## आख़िरी रन

| मेट्रिक | संख्या |
|---|---:|
| आख़िरी fresh रन में बनीं images | 100 |
| आख़िरी upload रन में नए URLs | 100 |
| ताज़ा खबरें (manifest) | 100 |
| prompts/images (manifest) | 200 |
| verify Catbox URLs (manifest) | 200 |
| pending / invalid | 0 |
| कुल generation/upload runs | 7 |
| editorial pool entries (कुल) | 771 |
| बिना verify flag वाले Catbox URLs | 42 |
| खराब/placeholder Catbox URLs | 64 |
| बिना http URL वाली entries | 18 |
| editorial_catbox_urls.txt लाइनें | 445 |
| GitHub में track image फ़ाइलें | 188 |
| world_ai_images_uploaded tracker | 200 |

## कुल इमेज स्टॉक (verify)

| मेट्रिक | संख्या |
|---|---:|
| कुल verify pool images | 647 |
| इसमें fresh-news manifest images | 200 |
| अभी unused — पूरा verify pool | 571 |
| अभी unused — fresh-news rotation | 196 |
| 1 बार इस्तेमाल | 71 |
| 2 बार इस्तेमाल | 4 |
| 3 बार इस्तेमाल | 1 |
| 4+ बार इस्तेमाल | 0 |
| कुल इस्तेमाल हुईं (verify) | 76 |

## 24 न्यूज़/दिन के हिसाब से स्टॉक

| हिसाब | बचा हुआ स्टॉक | दिन |
|---|---:|---:|
| पूरा verify pool, 1 image/न्यूज़ (24/दिन) | 571 | 23.8 दिन |
| पूरा verify pool, 2 image/न्यूज़ (48/दिन) | 571 | 11.9 दिन |
| सिर्फ़ fresh-news rotation, 1 image/न्यूज़ (24/दिन) | 196 | 8.2 दिन |
| सिर्फ़ fresh-news rotation, 2 image/न्यूज़ (48/दिन) | 196 | 4.1 दिन |

नोट: पिछले 24 घंटे में वास्तविक usage (summary) 4 है; ऊपर वाला हिसाब परेश के तय किए 24 न्यूज़/दिन पर आधारित है।

## कैटेगरी वाइज़ verify URLs (पूरा pool)

| कैटेगरी | URLs | हिस्सा |
|---|---:|---:|
| FRONTIER LLMS | 195 | 30.1% |
| ROBOTICS | 125 | 19.3% |
| SILICON & GPUS | 73 | 11.3% |
| AI INFRASTRUCTURE | 59 | 9.1% |
| JOBS & CAREERS | 28 | 4.3% |
| AGENTS & CODING | 24 | 3.7% |
| BUSINESS & FINANCE | 24 | 3.7% |
| WORLD & GEOPOLITICS | 22 | 3.4% |
| QUANTUM & SCIENCE | 14 | 2.2% |
| AI DATACENTERS | 10 | 1.5% |
| BIOTECH & AI HEALTH | 10 | 1.5% |
| EDUCATION & EDTECH AI | 10 | 1.5% |
| REAL-WORLD IMPACT | 8 | 1.2% |
| AI ETHICS & SAFETY | 6 | 0.9% |
| LEGAL & COMPLIANCE AI | 6 | 0.9% |
| FINTECH & TRADING AI | 4 | 0.6% |
| OCEAN & MARINE AI | 4 | 0.6% |
| SCIENTIFIC DISCOVERY | 4 | 0.6% |
| WEARABLES & BCI | 4 | 0.6% |
| DEFENSE & AI | 3 | 0.5% |
| GAMING & SIMULATION AI | 2 | 0.3% |
| INSURANCE & RISK AI | 2 | 0.3% |
| JOURNALISM & PUBLISHING | 2 | 0.3% |
| OPEN SOURCE | 2 | 0.3% |
| QUANTUM COMPUTING | 2 | 0.3% |
| RETAIL & ECOMMERCE AI | 2 | 0.3% |
| SUPPLY CHAIN & LOGISTICS | 2 | 0.3% |

## फ़ाइलें

- स्रोत: `ainews_image_summary.json`, `ainews_image_manifest.json`, `world_ai_images_uploaded.json`, `ai_editorial_pool.json`
- यह फ़ाइल हर `/AINews` रन के `summary` चरण के बाद दोबारा बनी है।
- usage के आँकड़े सिर्फ़ `url_verified=true` वाली entries से गिने जाते हैं; dormant/खराब URLs शामिल नहीं।
- GitHub पर असली image फ़ाइलें अलग हैं; Catbox URLs CDN पर रहते हैं और उनकी गिनती ऊपर अलग दिखाई गई है।
