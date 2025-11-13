# Dimension Generator (fal.ai)

AI-powered system for generating dimension-annotated product images using fal.ai's image editing API. Your product images remain completely unchanged while AI adds professional dimension labels with arrows.

## 📋 Table of Contents

- [Features](#features)
- [Setup](#setup)
- [Complete Workflow](#complete-workflow)
- [Configuration](#configuration)
- [Products JSON Format](#products-json-format)
- [Report Generation](#report-generation)
- [How It Works](#how-it-works)
- [Troubleshooting](#troubleshooting)

## ✨ Features

✅ **AI-Powered**: Uses fal.ai's Gemini model for intelligent image editing  
✅ **Product Preserved**: Your product images remain completely unchanged  
✅ **Automatic Annotations**: AI adds dimension arrows with numeric-only labels  
✅ **Batch Processing**: Process multiple products in one run  
✅ **Flexible Dimensions**: Supports width, height, depth (seat_height optional)  
✅ **Mask Support**: Optional mask protection for precise editing  
✅ **Unit Configuration**: Switch between inches (in) or centimeters (cm)  
✅ **HTML Report**: Generate beautiful HTML reports of all products  
✅ **Professional Output**: Clean white background with realistic shadows and typography

## 🚀 Setup

### 1. Install Dependencies

```bash
pip install -r requirements.txt
```

Required packages:
- `fal-client` - fal.ai Python client
- `requests` - HTTP requests for downloading results
- `python-dotenv` - Environment variable management (optional)

### 2. Get Your fal.ai API Key

1. Sign up at [fal.ai](https://fal.ai)
2. Get your API key from the [dashboard](https://fal.ai/dashboard)
3. Set it as an environment variable:

```bash
# Windows PowerShell
$env:FAL_KEY="your_key_here"

# Windows CMD
set FAL_KEY=your_key_here

# Linux/Mac
export FAL_KEY=your_key_here
```

Or create a `.env` file in the project root:
```
FAL_KEY=your_key_here
```

### 3. Folder Structure

```
dimension_generator/
├── main.py              # Main processing script
├── generate_report.py    # HTML report generator
├── products.json        # Product configuration
├── requirements.txt     # Python dependencies
├── assets/              # Input product images
│   ├── sofa.png
│   ├── chair.jpg
│   └── ...
└── output/              # Generated dimension images
    ├── sofa_dims.png
    ├── chair_dims.png
    └── ...
```

### 4. Place Product Images

Add your product images to the `assets/` folder:
- `sofa.png`
- `chair.jpg`
- `table.webp`
- etc.

### 5. Configure Products

Edit `products.json` with your product information (see [Products JSON Format](#products-json-format))

## 🔄 Complete Workflow

### Step 1: Prepare Products Configuration

Edit `products.json`:

```json
[
  {
    "image": "sofa.png",
    "name": "3-Seater Sofa",
    "dimensions": {
      "width": 75,
      "height": 34,
      "depth": 33
    }
  },
  {
    "image": "chair.jpg",
    "name": "Modern Chair",
    "mask": "chair_mask.png",
    "dimensions": {
      "width": 26,
      "height": 33,
      "depth": 27.5
    }
  }
]
```

### Step 2: Run Main Processing Script

```bash
python main.py
```

**What happens:**

1. **Load Configuration**
   - Reads `products.json`
   - Validates FAL_KEY environment variable
   - Checks for required directories

2. **For Each Product:**
   
   a. **Image Upload**
      - Checks if image is URL or local file
      - If local: Uploads to fal.ai using `fal-ai/file-to-url`
      - Falls back to base64 encoding if upload fails
      - Returns image URL for processing
   
   b. **Mask Upload (Optional)**
      - If `mask` field exists in product config
      - Uploads mask image (black = protected product, white = editable background)
      - Uses lower strength (0.18) for masked edits
   
   c. **Prompt Generation**
      - Converts dimensions to selected unit (in/cm)
      - Builds explicit prompt with:
        - Product preservation instructions
        - Arrow placement specifications:
          - Height arrow: LEFT outside
          - Width arrow: BOTTOM outside
          - Depth arrow: LEFT outside
        - Numeric-only labels (e.g., "190 in")
        - No words like "width", "height", "depth" in labels
        - White background, thin black arrows
        - No person or props
   
   d. **AI Processing**
      - Calls `fal-ai/gemini-25-flash-image/edit`
      - Passes image URL, optional mask URL, and prompt
      - Uses configured strength and guidance scale
      - Waits for processing completion
   
   e. **Download & Save**
      - Downloads generated image from fal.ai
      - Saves to `output/{image_name}_dims.png`
      - Prints success message

3. **Summary**
   - Displays total products processed
   - Shows success count

### Step 3: Generate HTML Report

```bash
python generate_report.py
```

**What happens:**

1. **Data Collection**
   - Reads `products.json` for product information
   - Scans `assets/` folder for input images
   - Scans `output/` folder for generated images
   - Maps products to their input/output files

2. **HTML Generation**
   - Creates beautiful HTML report with:
     - Header with timestamp
     - Statistics dashboard (total products, generated, completed)
     - Product cards showing:
       - Product name
       - Input asset image
       - Output dimension image
       - Dimensions table (width, height, depth)
     - Responsive design for mobile/desktop
     - Professional styling with gradients and hover effects

3. **Output**
   - Saves `report.html` in the project root
   - Open in browser to view

### Complete Workflow Diagram

```
┌─────────────────┐
│ products.json   │
│ (Configuration) │
└────────┬────────┘
         │
         ▼
┌─────────────────┐
│   main.py        │
│  (Processing)    │
└────────┬────────┘
         │
         ├──► Upload images to fal.ai
         │
         ├──► Generate AI prompts
         │
         ├──► Call fal.ai API
         │
         └──► Download & save results
              │
              ▼
         ┌─────────────┐
         │ output/      │
         │ (Generated)  │
         └─────────────┘
              │
              ▼
┌──────────────────────┐
│ generate_report.py   │
│  (Report Generator)   │
└──────────┬───────────┘
           │
           ▼
    ┌──────────────┐
    │ report.html  │
    │ (View Report) │
    └──────────────┘
```

## 📸 Input/Output Comparison

Here are examples showing the transformation from original product images to dimension-annotated versions:

### Example 1: Sofa

**Input (Original):**
```
assets/sofa.png
```
- Original product image with no annotations
- Clean product photography

**Output (With Dimensions):**
```
output/sofa_dims.png
```
- Same product image (completely unchanged)
- Dimension arrows added:
  - Height arrow on the left: `34 in`
  - Width arrow at the bottom: `75 in`
  - Depth arrow on the left: `33 in`
- Clean white background
- Professional infographic styling

**Dimensions:** Width: 75 in, Height: 34 in, Depth: 33 in

---

### Example 2: Chair

**Input (Original):**
```
assets/chair.jpg
```
- Original chair product image
- No dimension information

**Output (With Dimensions):**
```
output/chair_dims.png
```
- Original chair preserved exactly
- Dimension annotations added:
  - Height arrow on the left: `33 in`
  - Width arrow at the bottom: `26 in`
  - Depth arrow on the left: `27.5 in`
- Numeric-only labels (no words)
- Thin black arrows with modern typography

**Dimensions:** Width: 26 in, Height: 33 in, Depth: 27.5 in

---

### Example 3: Table

**Input (Original):**
```
assets/table.webp
```
- Original table product image
- Clean product photography

**Output (With Dimensions):**
```
output/table_dims.png
```
- Table image completely unchanged
- Professional dimension annotations:
  - Height arrow on the left: `14 in`
  - Width arrow at the bottom: `35.5 in`
  - Depth arrow on the left: `19.5 in`
- White background with realistic shadows
- Clean, modern design

**Dimensions:** Width: 35.5 in, Height: 14 in, Depth: 19.5 in

---

### Key Features Demonstrated

✅ **Product Preservation**: Original product images remain completely unchanged  
✅ **Professional Annotations**: Clean, infographic-style dimension arrows  
✅ **Numeric Labels**: Only numbers and units, no descriptive words  
✅ **Consistent Placement**: Height/depth on left, width at bottom  
✅ **Clean Background**: White background with realistic lighting  
✅ **No Props**: No person or additional objects added

## ⚙️ Configuration

### Main Script Configuration (`main.py`)

```python
# fal.ai Model
FAL_MODEL = "fal-ai/gemini-25-flash-image/edit"

# AI Behavior
STRENGTH = 0.25              # Lower = more faithful (0.2-0.4 recommended)
STRENGTH_WITH_MASK = 0.18   # For masked edits (more conservative)
GUIDANCE_SCALE = 7.5        # Higher = follows prompt more closely
NUM_INFERENCE_STEPS = 25    # Processing steps

# Units
UNITS = "in"                # "in" for inches or "cm" for centimeters
```

### Prompt Configuration

The prompt automatically:
- Defines width, height, depth clearly
- Specifies arrow placement (LEFT for height/depth, BOTTOM for width)
- Uses numeric-only labels (no words)
- Ensures product remains unchanged
- Adds white background with realistic lighting

### Mask Support

Optional mask images protect the product:
- **Black pixels** = Product (protected, won't be edited)
- **White pixels** = Background (editable, where arrows go)

To use masks:
1. Create mask image (same size as product image)
2. Paint product area black
3. Leave white margins where arrows should appear
4. Add `"mask": "mask_filename.png"` to product config

## 📝 Products JSON Format

Each product entry in `products.json`:

```json
{
  "image": "sofa.png",           // Required: Image filename or URL
  "name": "3-Seater Sofa",       // Optional: Display name
  "mask": "sofa_mask.png",        // Optional: Mask image for protection
  "dimensions": {                 // Required: Dimension object
    "width": 75,                  // Required: Width in inches
    "height": 34,                 // Required: Height in inches
    "depth": 33                   // Required: Depth in inches
  }
}
```

**Fields:**
- `image` (required): Filename in `assets/` folder or full URL
- `name` (optional): Product display name (defaults to image filename)
- `mask` (optional): Mask image filename for product protection
- `dimensions` (required): Object with:
  - `width` (required): Product width in inches
  - `height` (required): Product height in inches
  - `depth` (required): Product depth in inches

**Note:** Dimensions are always provided in inches in JSON, but displayed in the selected unit (in/cm) based on `UNITS` configuration.

## 📊 Report Generation

### Generate Report

```bash
python generate_report.py
```

### Report Features

- **Statistics Dashboard**
  - Total products configured
  - Number of generated images
  - Completion status

- **Product Cards**
  - Side-by-side input/output comparison
  - Dimensions table with all measurements
  - Product name and status

- **Visual Design**
  - Responsive grid layout
  - Professional styling
  - Hover effects
  - Mobile-friendly

### Report Output

The report is saved as `report.html` in the project root. Open it in any web browser to view.

## 🔧 How It Works

### Image Upload Process

1. **Check if URL or Local File**
   - If starts with `http://` or `https://` → Use directly
   - Otherwise → Treat as local file path

2. **Upload to fal.ai**
   - Primary: Uses `fal_client.subscribe("fal-ai/file-to-url")`
   - Fallback: Converts to base64 data URL if upload fails

3. **Return URL**
   - Returns URL for use in fal.ai API calls

### Prompt Building Process

1. **Unit Conversion**
   - Converts inches to selected unit (in/cm)
   - Rounds to whole numbers

2. **Dimension List**
   - Creates list of dimensions with values
   - Formats as "190 in" or "483 cm"

3. **Prompt Assembly**
   - Product preservation instructions
   - Explicit arrow placement (LEFT/BOTTOM)
   - Numeric-only label requirement
   - Background and styling instructions
   - No person/props instruction

### AI Processing

1. **API Call**
   - Subscribes to `fal-ai/gemini-25-flash-image/edit`
   - Passes image URL, optional mask, and prompt
   - Uses configured strength and guidance

2. **Queue Updates**
   - Monitors processing status
   - Displays progress logs

3. **Result Download**
   - Extracts image URL from result
   - Downloads image data
   - Saves to output folder

## 🐛 Troubleshooting

### "FAL_KEY environment variable not set"

**Solution:**
- Set the environment variable (see [Setup](#setup))
- Or create `.env` file with `FAL_KEY=your_key_here`
- Verify key is correct in fal.ai dashboard

### "Image not found" errors

**Solution:**
- Ensure product images are in `assets/` folder
- Check filenames in `products.json` match actual files
- Verify file extensions are correct

### "Upload failed" errors

**Solution:**
- Check internet connection
- Verify fal.ai API key is valid
- Check API rate limits in fal.ai dashboard
- Script will try base64 fallback automatically

### API rate limits

**Solution:**
- fal.ai has rate limits based on your plan
- Wait a few minutes and try again
- Consider processing products in smaller batches

### Generated images don't match expectations

**Solution:**
- Adjust `STRENGTH` (lower = more faithful to original)
- Increase `GUIDANCE_SCALE` (higher = follows prompt more closely)
- Use mask images for better product protection
- Check prompt clarity in `build_dimension_prompt()` function

### Report shows "Not generated yet"

**Solution:**
- Run `main.py` first to generate images
- Check `output/` folder for generated files
- Verify filenames match pattern: `{image_name}_dims.png`

## 📌 Notes

- **Local Images**: Automatically uploaded to fal.ai for processing
- **Image URLs**: Can use full URLs directly in `products.json` instead of local files
- **AI Model**: `fal-ai/gemini-25-flash-image/edit` is optimized for precise edits while preserving original product
- **Units**: Dimensions in JSON are always in inches; display unit is configurable
- **Mask Images**: Optional but recommended for best product protection
- **Batch Processing**: All products in `products.json` are processed in sequence
- **Error Handling**: Script continues processing other products if one fails

## 📚 Additional Resources

- [fal.ai Documentation](https://fal.ai/docs)
- [fal.ai Dashboard](https://fal.ai/dashboard)
- [Python Environment Variables](https://docs.python.org/3/library/os.html#os.getenv)

---

**Version:** 1.0  
**Last Updated:** 2025  
**Powered by:** fal.ai Gemini Model
