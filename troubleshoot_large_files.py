#!/usr/bin/env python3
"""
Troubleshooting script for large Excel files
"""

import openpyxl
import sys
from pathlib import Path

def analyze_excel_file(file_path):
    """Analyze Excel file to understand why it might cause LibreOffice to crash"""
    
    print(f"🔍 Analyzing Excel file: {file_path}")
    print("=" * 60)
    
    try:
        # Basic file info
        file_size = Path(file_path).stat().st_size
        print(f"📁 File size: {file_size:,} bytes ({file_size/1024/1024:.1f} MB)")
        
        # Load workbook
        wb = openpyxl.load_workbook(file_path, data_only=False)
        
        print(f"📊 Number of worksheets: {len(wb.worksheets)}")
        
        for idx, ws in enumerate(wb.worksheets):
            print(f"\n📄 Sheet {idx+1}: '{ws.title}'")
            
            # Get dimensions
            max_row = ws.max_row
            max_col = ws.max_column
            print(f"   📐 Dimensions: {max_row} rows × {max_col} columns")
            
            # Count cells with data
            data_cells = 0
            formula_cells = 0
            
            for row in ws.iter_rows(max_row=min(max_row, 1000), max_col=min(max_col, 100)):
                for cell in row:
                    if cell.value is not None:
                        data_cells += 1
                        if isinstance(cell.value, str) and cell.value.startswith('='):
                            formula_cells += 1
            
            print(f"   📊 Data cells (sampled): {data_cells}")
            print(f"   🧮 Formula cells (sampled): {formula_cells}")
            
            # Check for charts
            charts = len(ws._charts) if hasattr(ws, '_charts') else 0
            print(f"   📈 Charts: {charts}")
            
            # Check for images
            images = len(ws._images) if hasattr(ws, '_images') else 0
            print(f"   🖼️ Images: {images}")
            
            # Check for merged cells
            merged_ranges = len(ws.merged_cells.ranges) if ws.merged_cells else 0
            print(f"   🔗 Merged cell ranges: {merged_ranges}")
            
        print(f"\n💡 Analysis complete!")
        
        # Recommendations
        print("\n🔧 Recommendations for conversion:")
        print("   1. Try converting individual sheets")
        print("   2. Remove or simplify charts and images")
        print("   3. Convert to simpler Excel format first")
        print("   4. Use alternative conversion tools")
        
        return True
        
    except Exception as e:
        print(f"❌ Error analyzing file: {e}")
        return False

def create_simplified_version(input_path, output_path):
    """Create a simplified version of the Excel file"""
    
    print(f"\n🔧 Creating simplified version: {output_path}")
    
    try:
        # Load workbook with data only
        wb = openpyxl.load_workbook(input_path, data_only=True)
        
        # Create new workbook
        new_wb = openpyxl.Workbook()
        new_wb.remove(new_wb.active)  # Remove default sheet
        
        for ws in wb.worksheets:
            # Create new sheet
            new_ws = new_wb.create_sheet(title=ws.title)
            
            # Copy only values (no formulas, charts, images)
            for row in ws.iter_rows(values_only=True):
                if any(cell is not None for cell in row):
                    new_ws.append(row)
        
        # Save simplified version
        new_wb.save(output_path)
        print(f"✅ Simplified version saved: {output_path}")
        return True
        
    except Exception as e:
        print(f"❌ Error creating simplified version: {e}")
        return False

if __name__ == "__main__":
    file_path = "/Users/runchuanfeng/Documents/work_folder/Socratics_ai/Libre/export-test11-2025-09-04.socraticsai.xlsx"
    
    if not Path(file_path).exists():
        print(f"❌ File not found: {file_path}")
        sys.exit(1)
    
    # Analyze the file
    analyze_excel_file(file_path)
    
    # Create simplified version
    simplified_path = "simplified.xlsx"
    if create_simplified_version(file_path, simplified_path):
        print(f"\n🧪 Test the simplified version:")
        print(f"   curl -X POST 'http://localhost:8085/convert/excel-to-pdf' \\")
        print(f"        -F 'file=@{simplified_path}' \\")
        print(f"        --output simplified_converted.pdf")
