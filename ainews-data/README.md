# AINews data folder

यह फ़ोल्डर हर `/AINews` रन के बाद आख़िरी सच्ची inventory टेबल रखता है।

- खोलें: [`latest_data_table.md`](latest_data_table.md)
- दोबारा बनाने के लिए repo root से चलाएँ: `python ainews_data_table.py`
- स्क्रिप्ट `ainews_image_summary.json`, `ainews_image_manifest.json`, `world_ai_images_uploaded.json` और `ai_editorial_pool.json` से सिर्फ़ verify डेटा पढ़ती है।
- टेबल में कुल pool entries और उपयोगी `url_verified` entries अलग-अलग दिखती हैं; बिना verify flag वाली URLs आगे नहीं चुनी जातीं।
- dormant URLs को HTTP + image-magic verify करके active करने के लिए: `python verify_dormant_pool_urls.py`।
- खराब-format/sitemap/खाली URLs को download + PIL-check + Catbox re-upload से बचाने के लिए: `python rescue_bad_pool_urls.py`।
- यह फ़ोल्डर केवल data/display के लिए है; site UI को छूता नहीं।
