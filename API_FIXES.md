# Phase 2 API Integration Fixes

## Issues Found

### 1. Apify (404 Error)
**Problem**: Actor endpoint not found  
**Cause**: `compass/crawler-google-places` might not be the correct actor ID

**Solution**: Use alternative actor or direct actor path:
- Try: `apify/google-maps-scraper` (more common)
- Or: `curious_coder/google_maps_scraper`
- Or: Use the actor ID directly from Apify console

**Action**: Verify correct actor ID from your Apify account

### 2. Lemlist (405 Error)
**Problem**: Method not allowed (POST returned 405)

**Solution**: Lemlist email finder might:
- Use GET instead of POST
- Have a different endpoint format
- Require different authentication headers

**Action**: Check Lemlist API docs for correct endpoint

### 3. Turso (400 Error - Missing field `requests`)
**Problem**: API expects `requests` not `queries`

**Fix**: Change Turso request format from:
```json
{
  "queries": [...]
}
```

To:
```json
{
  "requests": [...]
}
```

### 4. Smartlead (SSL Error)
**Problem**: TLS/SSL certificate issue with `api.smartlead.io`

**Solution**:
- Try alternative domain: `api.smartlead.app` or check their docs
- May need to use HTTP instead of HTTPS
- Or Smartlead may have changed their API domain

---

## Recommended Next Steps

1. **For Apify**: Log into your Apify account and verify the correct actor ID or use the directly available actors
2. **For Lemlist**: Check Lemlist API documentation for email finder endpoint
3. **For Turso**: Change `queries` to `requests` in the REST API call
4. **For Smartlead**: Verify the correct API endpoint domain

## Using Local/Mock Data as Fallback

Until APIs are fully working, you can run Phase 1 workflow which uses mock data:

```bash
python scripts/orchestrate_workflow.py "Find 50 gym owners in Toronto"
```

This will:
✅ Generate mock leads
✅ Score and tier them
✅ Create email sequences
✅ Prepare Smartlead campaign

Then transition to real APIs once endpoints are verified.

---

**Status**: Ready to fix APIs once correct endpoints are confirmed
