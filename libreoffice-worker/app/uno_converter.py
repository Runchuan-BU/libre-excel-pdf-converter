#!/usr/bin/env python3
"""
LibreOffice UNO converter for Excel to PDF conversion
"""

import os
import sys
import traceback
from pathlib import Path
from typing import Optional

# Import UNO
try:
    import uno
    from com.sun.star.beans import PropertyValue
    from com.sun.star.connection import NoConnectException
    UNO_AVAILABLE = True
except ImportError as e:
    print(f"UNO import failed: {e}")
    UNO_AVAILABLE = False

class LibreOfficeConverter:
    """LibreOffice UNO-based converter"""
    
    def __init__(self, uno_port: int = 2002, uno_host: str = "localhost"):
        self.uno_port = uno_port
        self.uno_host = uno_host
        self.desktop = None
        
    async def check_connection(self) -> bool:
        """Check if LibreOffice UNO service is available"""
        if not UNO_AVAILABLE:
            return False
            
        try:
            # Try to connect to UNO
            localContext = uno.getComponentContext()
            resolver = localContext.ServiceManager.createInstanceWithContext(
                "com.sun.star.bridge.UnoUrlResolver", localContext
            )
            
            connection_string = f"uno:socket,host={self.uno_host},port={self.uno_port};urp;StarOffice.ComponentContext"
            context = resolver.resolve(connection_string)
            
            # Get desktop
            desktop = context.ServiceManager.createInstanceWithContext(
                "com.sun.star.frame.Desktop", context
            )
            
            self.desktop = desktop
            return True
            
        except Exception as e:
            print(f"UNO connection failed: {e}")
            return False
    
    async def convert_to_pdf(self, input_path: str, output_path: str) -> bool:
        """
        Convert Excel file to PDF using LibreOffice UNO
        
        Args:
            input_path: Path to input Excel file
            output_path: Path for output PDF file
            
        Returns:
            bool: True if conversion successful, False otherwise
        """
        if not UNO_AVAILABLE:
            print("UNO not available")
            return False
        
        document = None
        try:
            # Ensure we have a connection
            if not self.desktop:
                connected = await self.check_connection()
                if not connected:
                    print("Failed to connect to LibreOffice")
                    return False
            
            # Convert file paths to URLs
            input_url = Path(input_path).as_uri()
            output_url = Path(output_path).as_uri()
            
            print(f"Converting: {input_url} -> {output_url}")
            print(f"Input file size: {os.path.getsize(input_path)} bytes")
            
            # Load properties for opening the document
            load_props = (
                PropertyValue("Hidden", 0, True, 0),
                PropertyValue("ReadOnly", 0, False, 0),
                PropertyValue("MacroExecutionMode", 0, 0, 0),  # Disable macros
                PropertyValue("UpdateDocMode", 0, 0, 0),       # Don't update links
            )
            
            print("Loading document...")
            # Open the document with timeout simulation
            document = self.desktop.loadComponentFromURL(
                input_url, "_blank", 0, load_props
            )
            
            if not document:
                print("Failed to load document")
                return False
            
            print("Document loaded successfully")
            
            # Set document options for grid printing
            
            try:
                # Get local context for configuration
                localContext = uno.getComponentContext()
                config_provider = localContext.ServiceManager.createInstance("com.sun.star.configuration.ConfigurationProvider")
                
                # Try to set global calc options for grid printing
                calc_config = PropertyValue("nodepath", 0, "/org.openoffice.Office.Calc/Layout/Other", 0)
                config_access = config_provider.createInstanceWithArguments(
                    "com.sun.star.configuration.ConfigurationUpdateAccess", (calc_config,)
                )
                
                if config_access:
                    config_access.setPropertyValue("Grid", True)
                    config_access.commitChanges()
                    print("Set global grid option")
                    
            except Exception as config_e:
                print(f"Could not set config: {config_e}")
            
            # Add actual borders to simulate grid lines
            try:
                from com.sun.star.table import BorderLine2
                
                # Create visible border style
                border_line = BorderLine2()
                border_line.Color = 0x000000  # Black color for visibility
                border_line.InnerLineWidth = 0
                border_line.OuterLineWidth = 20  # Thicker line (in 1/100mm)
                border_line.LineDistance = 0
                border_line.LineStyle = 1  # SOLID
                
                sheets = document.getSheets()
                for i in range(sheets.getCount()):
                    sheet = sheets.getByIndex(i)
                    print(f"Adding borders to sheet {i+1}: {sheet.getName()}")
                    
                    # Ensure page style PrintGrid and headers are enabled for this sheet
                    try:
                        controller = document.getCurrentController()
                        controller.setActiveSheet(sheet)
                        
                        # Get the actual page style name used by this sheet
                        page_style_name = sheet.getPropertyValue("PageStyle")
                        print(f"Sheet {i+1} uses page style: {page_style_name}")
                        
                        # Get the page styles collection and the specific style
                        page_styles = document.getStyleFamilies().getByName("PageStyles")
                        current_style = page_styles.getByName(page_style_name)
                        
                        # Set print options on the actual page style
                        current_style.setPropertyValue("PrintGrid", True)
                        current_style.setPropertyValue("PrintHeaders", True)  # Row/column headers (A, B, C... and 1, 2, 3...)
                        
                        # Verify the settings
                        grid_set = current_style.getPropertyValue("PrintGrid")
                        headers_set = current_style.getPropertyValue("PrintHeaders")
                        print(f"Sheet {i+1} ({page_style_name}): PrintGrid={grid_set}, PrintHeaders={headers_set}")
                        
                    except Exception as e:
                        print(f"Could not set print options on sheet {i+1}: {e}")
                    
                    # Get used range
                    cursor = sheet.createCursor()
                    cursor.gotoStartOfUsedArea(False)
                    cursor.gotoEndOfUsedArea(True)
                    
                    start_col = cursor.getRangeAddress().StartColumn
                    start_row = cursor.getRangeAddress().StartRow
                    end_col = cursor.getRangeAddress().EndColumn
                    end_row = cursor.getRangeAddress().EndRow
                    
                    print(f"Used range: {start_col}:{start_row} to {end_col}:{end_row}")
                    
                    # Add borders to each cell in used range (remove artificial limits)
                    max_rows = min(end_row + 1, start_row + 100)  # Reasonable limit for performance
                    max_cols = min(end_col + 1, start_col + 50)   # Reasonable limit for performance
                    
                    print(f"Will add borders to {max_rows - start_row} rows and {max_cols - start_col} columns")
                    
                    for row in range(start_row, max_rows):
                        for col in range(start_col, max_cols):
                            try:
                                cell = sheet.getCellByPosition(col, row)
                                cell.setPropertyValue("RightBorder", border_line)
                                cell.setPropertyValue("LeftBorder", border_line)
                                cell.setPropertyValue("TopBorder", border_line)
                                cell.setPropertyValue("BottomBorder", border_line)
                            except Exception:
                                pass
                    
                    print(f"Added borders to sheet {i+1}")
                            
            except Exception as e:
                print(f"Warning: Could not add borders: {e}")
            
            # PDF export properties - focus on the correct filter parameters
            export_props = (
                PropertyValue("FilterName", 0, "calc_pdf_Export", 0),
                PropertyValue("Overwrite", 0, True, 0),
                PropertyValue("Quality", 0, 90, 0),           # High quality
                PropertyValue("ReduceImageResolution", 0, False, 0),
                PropertyValue("MaxImageResolution", 0, 600, 0),
                # Correct grid line parameter for Calc PDF export
                PropertyValue("PrintGrid", 0, True, 0),
                PropertyValue("ExportNotes", 0, False, 0),
                PropertyValue("ExportNotesPages", 0, False, 0),
                PropertyValue("EmbedStandardFonts", 0, True, 0),
                PropertyValue("ExportFormFields", 0, False, 0),
            )
            
            print("Exporting to PDF...")
            # Export to PDF
            document.storeToURL(output_url, export_props)
            print("Export completed")
            
            # Check if output file was created
            if os.path.exists(output_path):
                file_size = os.path.getsize(output_path)
                print(f"Conversion successful: {output_path} ({file_size} bytes)")
                return True
            else:
                print("Output file was not created")
                return False
                
        except Exception as e:
            print(f"Conversion failed: {traceback.format_exc()}")
            return False
            
        finally:
            # Always try to close the document
            if document:
                try:
                    print("Closing document...")
                    document.close(True)
                    print("Document closed")
                except Exception as e:
                    print(f"Error closing document: {e}")
