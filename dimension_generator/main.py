import json
import os
import base64
import requests
try:
    from dotenv import load_dotenv
    load_dotenv()
except ImportError:
    pass  # dotenv is optional

import fal_client

# ---------- CONFIG ----------
ASSETS_DIR = "assets"
OUTPUT_DIR = "output"
DATA_FILE = "products.json"

FAL_MODEL = "fal-ai/gemini-25-flash-image/edit"
STRENGTH = 0.25  # Keep original product mostly unchanged
GUIDANCE_SCALE = 7.5  # How closely to follow prompt
NUM_INFERENCE_STEPS = 25

# Units configuration: "in" or "cm"
UNITS = "in"
STRENGTH_WITH_MASK = 0.18  # Recommendation for masked edits

# Ensure directories exist
os.makedirs(OUTPUT_DIR, exist_ok=True)
os.makedirs(ASSETS_DIR, exist_ok=True)

# Check if data file exists
if not os.path.exists(DATA_FILE):
    raise FileNotFoundError(
        f"Products data file not found: {DATA_FILE}\n"
        f"Please create {DATA_FILE} with your product information."
    )


def upload_image_to_fal(image_path):
    """Upload a local image file to fal.ai and return the URL."""
    print(f"[Upload] Uploading {image_path} to fal.ai...")
    try:
        # Try using fal_client's file upload
        with open(image_path, "rb") as f:
            result = fal_client.subscribe(
                "fal-ai/file-to-url",
                arguments={"file": f},
            )
            if result and "url" in result:
                return result["url"]
            elif isinstance(result, dict) and "url" in result:
                return result["url"]
            else:
                raise Exception(f"Upload failed: {result}")
    except Exception as e1:
        print(f"[Upload] Method 1 failed: {e1}")
        try:
            # Alternative: Convert to base64 data URL
            print(f"[Upload] Trying base64 encoding...")
            with open(image_path, "rb") as f:
                image_data = f.read()
                image_base64 = base64.b64encode(image_data).decode('utf-8')
                # Determine MIME type from file extension
                ext = os.path.splitext(image_path)[1].lower()
                mime_types = {'.png': 'image/png', '.jpg': 'image/jpeg', '.jpeg': 'image/jpeg'}
                mime_type = mime_types.get(ext, 'image/png')
                data_url = f"data:{mime_type};base64,{image_base64}"
                return data_url
        except Exception as e2:
            raise Exception(f"All upload methods failed. Last error: {e2}")


def get_image_url(image_path_or_url):
    """Get image URL - either use provided URL or upload local file."""
    # Check if it's already a URL
    if image_path_or_url.startswith(("http://", "https://")):
        return image_path_or_url
    
    # It's a local file path
    local_path = os.path.join(ASSETS_DIR, image_path_or_url)
    if not os.path.exists(local_path):
        raise FileNotFoundError(f"Image not found: {local_path}")
    
    # Upload to fal.ai
    return upload_image_to_fal(local_path)


def build_dimension_prompt(dims, product_name=None, use_mask=False):
    """Build a prompt for fal.ai with dimension information.

    The prompt is explicit about arrow placement and keeps labels numeric-only.
    """
    width = dims.get("width")
    height = dims.get("height")
    depth = dims.get("depth")
    seat = dims.get("seat_height")
    
    # Choose unit system
    if UNITS == "cm":
        def to_unit(x): return round(x * 2.54) if x is not None else None
        unit_suffix = "cm"
    else:
        def to_unit(x): return x if x is not None else None
        unit_suffix = "in"

    width_u = to_unit(width)
    height_u = to_unit(height)
    depth_u = to_unit(depth)
    seat_u = to_unit(seat)
    
    # Build dimension list (numeric only, no words like Width/Height/Depth)
    dimension_list = []
    if width_u is not None:
        dimension_list.append(f"{width_u} {unit_suffix}")
    if height_u is not None:
        dimension_list.append(f"{height_u} {unit_suffix}")
    if depth_u is not None:
        dimension_list.append(f"{depth_u} {unit_suffix}")
    if seat_u is not None:
        dimension_list.append(f"{seat_u} {unit_suffix}")
    
    dimensions_text = ", ".join(dimension_list)
    
    mask_clause = " Use the provided mask to protect the product pixels — only edit background margins. " if use_mask else ""

    explicit_parts = [
        "Keep the product completely unchanged — color, texture, shape and legs must remain identical.",
        mask_clause.strip(),
        "Definitions while interpreting the photo: Width = overall left-to-right span of the product; "
        "Height = vertical distance from the floor/ground to the highest visible point; "
        "Depth = front-to-back thickness measured along the ground plane (perspective baseline).",
        f"Add clean infographic-style arrows and numeric-only labels: {dimensions_text}.",
        "Labels must contain only the number and unit; do not include words like width or height.",
        "ONLY HAVE 3 ARROWS: Arrow placement and orientation:",
        f"- Height arrow: LEFT OUTSIDE of the product; label centered vertically reading \"{height_u} {unit_suffix}\"." if height_u is not None else "",
        f"- Width arrow: BOTTOM outside the footprint; horizontal arrow; label centered under the arrow reading \"{width_u} {unit_suffix}\"." if width_u is not None else "",
        f"- Depth arrow: LEFT OUTSIDE of the product; arrow should align with the ground plane direction (perspective) and read \"{depth_u} {unit_suffix}\"." if depth_u is not None else "",
        "Use thin black arrows and a modern sans-serif font. White background with realistic lighting.",
        "Do not add any person or additional objects."
    ]

    # Join non-empty parts
    prompt = " ".join([p for p in explicit_parts if p])
    
    return prompt


def on_queue_update(update):
    """Handle queue updates from fal.ai."""
    if isinstance(update, fal_client.InProgress):
        for log in update.logs:
            print(f"  [Log] {log.get('message', 'Processing...')}")


def process_product(product_info):
    """Process a single product through fal.ai."""
    product_name = product_info.get("name", os.path.splitext(product_info["image"])[0])
    print(f"\n[Processing] {product_name}")
    
    # Get image URL (upload if local)
    try:
        image_url = get_image_url(product_info["image"])
        print(f"[OK] Image ready: {image_url[:50]}...")
    except Exception as e:
        print(f"[ERROR] Error with image: {e}")
        return None
    
    # Optional mask
    mask_url = None
    if "mask" in product_info and product_info["mask"]:
        try:
            mask_url = get_image_url(product_info["mask"])
            print(f"[OK] Mask ready: {mask_url[:50]}...")
        except Exception as e:
            print(f"[WARNING] Mask specified but not usable: {e}")
            mask_url = None

    # Build prompt
    dims = product_info["dimensions"]
    prompt = build_dimension_prompt(dims, product_name, use_mask=bool(mask_url))
    print(f"[Prompt] {prompt[:100]}...")
    
    # Call fal.ai
    try:
        print("[API] Calling fal.ai API...")
        args = {
            "prompt": prompt,
            "image_urls": [image_url],
            "strength": STRENGTH_WITH_MASK if mask_url else STRENGTH,
            "guidance_scale": GUIDANCE_SCALE,
            "num_inference_steps": NUM_INFERENCE_STEPS
        }
        if mask_url:
            args["mask_urls"] = [mask_url]
        result = fal_client.subscribe(
            FAL_MODEL,
            arguments=args,
            with_logs=True,
            on_queue_update=on_queue_update,
        )
        
        # Download the result
        if result and "images" in result:
            image_url_result = result["images"][0]["url"]
            print(f"[OK] Generated image: {image_url_result}")
            
            # Download and save
            output_filename = f"{os.path.splitext(product_info['image'])[0]}_dims.png"
            output_path = os.path.join(OUTPUT_DIR, output_filename)
            
            response = requests.get(image_url_result)
            response.raise_for_status()
            with open(output_path, "wb") as f:
                f.write(response.content)
            
            print(f"[Saved] {output_path}")
            return output_path
        else:
            print(f"[ERROR] Unexpected result format: {result}")
            return None
            
    except Exception as e:
        print(f"[ERROR] Error processing with fal.ai: {e}")
        return None


# ---------- MAIN ----------
def main():
    # Check for FAL_KEY
    if not os.getenv("FAL_KEY"):
        print("[WARNING] FAL_KEY environment variable not set.")
        print("   Please set it with: export FAL_KEY=your_key_here")
        print("   Or create a .env file with: FAL_KEY=your_key_here")
        print("\n   Get your API key from: https://fal.ai/dashboard")
        return
    
    # Load products
    with open(DATA_FILE, "r") as f:
        products = json.load(f)
    
    print(f"[Info] Processing {len(products)} product(s) with fal.ai...\n")
    
    successful = 0
    for product_info in products:
        result = process_product(product_info)
        if result:
            successful += 1
    
    print(f"\n[Done] Successfully generated {successful}/{len(products)} dimension image(s).")


if __name__ == "__main__":
    main()
