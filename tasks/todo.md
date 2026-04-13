# Todo

## Image Extraction Feature
- [x] Add `utils/image_utils.py` — validate image files (PNG, JPG, JPEG, WEBP)
- [x] Add `extract_invoice_from_image()` to `extractor.py` — use Claude vision API
- [x] Update `app.py` — accept image uploads, route to correct extractor
- [x] No new dependencies needed (base64 is stdlib, anthropic SDK already supports vision)
- [ ] Test with sample invoice images
