import json
import os
from datetime import datetime

ASSETS_DIR = "assets"
OUTPUT_DIR = "output"
DATA_FILE = "products.json"
REPORT_FILE = "report.html"

def generate_html_report():
    # Load products data
    with open(DATA_FILE, "r") as f:
        products = json.load(f)
    
    # Get list of output files
    output_files = [f for f in os.listdir(OUTPUT_DIR) if f.endswith(('.png', '.jpg', '.jpeg', '.webp'))]
    
    # Create a mapping of product image to product info
    product_map = {}
    for product in products:
        image_name = product["image"]
        output_name = f"{os.path.splitext(image_name)[0]}_dims.png"
        product_map[image_name] = {
            "info": product,
            "output": output_name if output_name in output_files else None
        }
    
    # Generate HTML
    html = f"""<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Dimension Generator Report</title>
    <style>
        * {{
            margin: 0;
            padding: 0;
            box-sizing: border-box;
        }}
        body {{
            font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            padding: 20px;
            min-height: 100vh;
        }}
        .container {{
            max-width: 1400px;
            margin: 0 auto;
            background: white;
            border-radius: 10px;
            box-shadow: 0 10px 40px rgba(0,0,0,0.2);
            overflow: hidden;
        }}
        .header {{
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            color: white;
            padding: 30px;
            text-align: center;
        }}
        .header h1 {{
            font-size: 2.5em;
            margin-bottom: 10px;
        }}
        .header p {{
            font-size: 1.1em;
            opacity: 0.9;
        }}
        .stats {{
            display: flex;
            justify-content: space-around;
            padding: 20px;
            background: #f8f9fa;
            border-bottom: 2px solid #e9ecef;
        }}
        .stat-box {{
            text-align: center;
        }}
        .stat-box .number {{
            font-size: 2em;
            font-weight: bold;
            color: #667eea;
        }}
        .stat-box .label {{
            color: #6c757d;
            font-size: 0.9em;
            margin-top: 5px;
        }}
        .content {{
            padding: 30px;
        }}
        .product-grid {{
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(600px, 1fr));
            gap: 30px;
            margin-top: 20px;
        }}
        .product-card {{
            background: #f8f9fa;
            border-radius: 8px;
            padding: 20px;
            box-shadow: 0 2px 10px rgba(0,0,0,0.1);
            transition: transform 0.3s ease;
        }}
        .product-card:hover {{
            transform: translateY(-5px);
            box-shadow: 0 5px 20px rgba(0,0,0,0.15);
        }}
        .product-header {{
            display: flex;
            justify-content: space-between;
            align-items: center;
            margin-bottom: 20px;
            padding-bottom: 15px;
            border-bottom: 2px solid #dee2e6;
        }}
        .product-name {{
            font-size: 1.5em;
            font-weight: bold;
            color: #333;
        }}
        .product-image-section {{
            display: grid;
            grid-template-columns: 1fr 1fr;
            gap: 15px;
            margin-bottom: 20px;
        }}
        .image-box {{
            text-align: center;
        }}
        .image-box h3 {{
            font-size: 0.9em;
            color: #6c757d;
            margin-bottom: 10px;
            text-transform: uppercase;
            letter-spacing: 1px;
        }}
        .image-box img {{
            width: 100%;
            max-width: 300px;
            height: auto;
            border-radius: 8px;
            box-shadow: 0 2px 8px rgba(0,0,0,0.1);
            border: 2px solid #dee2e6;
        }}
        .dimensions {{
            background: white;
            padding: 15px;
            border-radius: 6px;
            border-left: 4px solid #667eea;
        }}
        .dimensions h3 {{
            font-size: 1em;
            color: #333;
            margin-bottom: 10px;
            text-transform: uppercase;
            letter-spacing: 1px;
        }}
        .dimension-list {{
            display: grid;
            grid-template-columns: repeat(3, 1fr);
            gap: 10px;
        }}
        .dimension-item {{
            text-align: center;
            padding: 10px;
            background: #f8f9fa;
            border-radius: 4px;
        }}
        .dimension-item .label {{
            font-size: 0.8em;
            color: #6c757d;
            text-transform: uppercase;
            margin-bottom: 5px;
        }}
        .dimension-item .value {{
            font-size: 1.3em;
            font-weight: bold;
            color: #667eea;
        }}
        .no-output {{
            color: #dc3545;
            font-style: italic;
            padding: 20px;
            text-align: center;
            background: #fff3cd;
            border-radius: 6px;
        }}
        .footer {{
            text-align: center;
            padding: 20px;
            color: #6c757d;
            border-top: 2px solid #e9ecef;
            background: #f8f9fa;
        }}
        @media (max-width: 768px) {{
            .product-grid {{
                grid-template-columns: 1fr;
            }}
            .product-image-section {{
                grid-template-columns: 1fr;
            }}
            .dimension-list {{
                grid-template-columns: 1fr;
            }}
        }}
    </style>
</head>
<body>
    <div class="container">
        <div class="header">
            <h1>📐 Dimension Generator Report</h1>
            <p>Generated on {datetime.now().strftime('%B %d, %Y at %I:%M %p')}</p>
        </div>
        
        <div class="stats">
            <div class="stat-box">
                <div class="number">{len(products)}</div>
                <div class="label">Total Products</div>
            </div>
            <div class="stat-box">
                <div class="number">{len(output_files)}</div>
                <div class="label">Generated Images</div>
            </div>
            <div class="stat-box">
                <div class="number">{len([p for p in product_map.values() if p['output']])}</div>
                <div class="label">Completed</div>
            </div>
        </div>
        
        <div class="content">
            <div class="product-grid">
"""
    
    # Add product cards
    for image_name, product_data in product_map.items():
        product = product_data["info"]
        output_file = product_data["output"]
        dims = product["dimensions"]
        
        # Check if files exist
        input_path = os.path.join(ASSETS_DIR, image_name)
        input_exists = os.path.exists(input_path)
        output_path = os.path.join(OUTPUT_DIR, output_file) if output_file else None
        output_exists = output_path and os.path.exists(output_path)
        
        html += f"""
                <div class="product-card">
                    <div class="product-header">
                        <div class="product-name">{product.get('name', image_name)}</div>
                    </div>
                    
                    <div class="product-image-section">
                        <div class="image-box">
                            <h3>Input Asset</h3>
                            {'<img src="' + input_path.replace('\\', '/') + '" alt="Input">' if input_exists else '<div class="no-output">Image not found</div>'}
                        </div>
                        <div class="image-box">
                            <h3>Output (with Dimensions)</h3>
                            {'<img src="' + output_path.replace('\\', '/') + '" alt="Output">' if output_exists else '<div class="no-output">Not generated yet</div>'}
                        </div>
                    </div>
                    
                    <div class="dimensions">
                        <h3>Dimensions (inches)</h3>
                        <div class="dimension-list">
                            <div class="dimension-item">
                                <div class="label">Width</div>
                                <div class="value">{dims.get('width', 'N/A')}</div>
                            </div>
                            <div class="dimension-item">
                                <div class="label">Height</div>
                                <div class="value">{dims.get('height', 'N/A')}</div>
                            </div>
                            <div class="dimension-item">
                                <div class="label">Depth</div>
                                <div class="value">{dims.get('depth', 'N/A')}</div>
                            </div>
                        </div>
                    </div>
                </div>
"""
    
    html += """
            </div>
        </div>
        
        <div class="footer">
            <p>Dimension Generator - AI-Powered Product Image Annotation</p>
            <p>Powered by fal.ai</p>
        </div>
    </div>
</body>
</html>
"""
    
    # Write HTML file
    with open(REPORT_FILE, "w", encoding="utf-8") as f:
        f.write(html)
    
    print(f"[Report] Generated: {REPORT_FILE}")
    print(f"[Report] Open {REPORT_FILE} in your browser to view the report.")


if __name__ == "__main__":
    generate_html_report()

