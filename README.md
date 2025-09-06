# LibreOffice Excel to PDF Converter

A containerized service for converting Excel files (.xlsx, .xls) to PDF using LibreOffice UNO (Universal Network Objects) API. This service provides a REST API for high-quality Excel-to-PDF conversion with grid lines and proper formatting.

## Features

- **High-Quality Conversion**: Uses LibreOffice Calc engine for accurate rendering
- **Grid Lines Support**: Preserves Excel grid lines in PDF output
- **RESTful API**: Simple HTTP endpoints for file conversion
- **Dockerized**: Easy deployment with Docker and Docker Compose
- **Health Monitoring**: Built-in health check endpoints
- **Error Handling**: Robust error handling and cleanup
- **Large File Support**: Optimized for handling complex Excel files

## Quick Start

### Using Docker Compose (Recommended)

1. **Clone and navigate to the project:**
   ```bash
   git clone <repository-url>
   cd Libre
   ```

2. **Start the service:**
   ```bash
   docker-compose up -d
   ```

3. **Test the conversion:**
   ```bash
   curl -X POST 'http://localhost:8085/convert/excel-to-pdf' \
        -F 'file=@your-file.xlsx' \
        --output converted.pdf
   ```

### Manual Docker Build

```bash
# Build the image
docker build -t libreoffice-worker ./libreoffice-worker

# Run the container
docker run -p 8085:8080 libreoffice-worker
```

## API Documentation

### Base URL
```
http://localhost:8085
```

### Endpoints

#### `GET /`
Root endpoint with API information.

**Response:**
```json
{
  "message": "LibreOffice Excel to PDF Converter",
  "endpoints": {
    "health": "/health",
    "convert": "/convert/excel-to-pdf",
    "docs": "/docs"
  }
}
```

#### `GET /health`
Health check endpoint to verify service status.

**Response:**
```json
{
  "status": "healthy",
  "service": "libreoffice-worker"
}
```

#### `POST /convert/excel-to-pdf`
Convert Excel file to PDF.

**Request:**
- Method: `POST`
- Content-Type: `multipart/form-data`
- Body: Form data with `file` field containing Excel file

**Parameters:**
- `file` (required): Excel file (.xlsx or .xls)

**Response:**
- Content-Type: `application/pdf`
- Headers: `Content-Disposition: attachment; filename="converted.pdf"`
- Body: PDF file content

**Example:**
```bash
curl -X POST 'http://localhost:8085/convert/excel-to-pdf' \
     -F 'file=@spreadsheet.xlsx' \
     --output result.pdf
```

**Error Responses:**
- `400`: Invalid file type (only .xlsx and .xls supported)
- `500`: Conversion failed or internal server error
- `503`: LibreOffice service unavailable

## Project Structure

```
Libre/
├── docker-compose.yaml          # Main compose configuration
├── libreoffice-worker/         # Worker service directory
│   ├── Dockerfile              # Container definition
│   ├── start.sh               # Service startup script
│   └── app/                   # FastAPI application
│       ├── __init__.py
│       ├── main.py            # Main API application
│       └── uno_converter.py   # LibreOffice UNO converter
├── test.py                    # Test script for API
├── troubleshoot_large_files.py # File analysis utility
├── fonts/                     # Additional fonts (if needed)
├── macros/                    # LibreOffice macros (if needed)
└── *.xlsx                     # Sample Excel files
```

## Configuration

### Environment Variables

The service can be configured using environment variables in `docker-compose.yaml`:

| Variable | Default | Description |
|----------|---------|-------------|
| `UNOPORT` | `2002` | LibreOffice UNO listener port |
| `HASURA_GRAPHQL_ENDPOINT` | - | Hasura GraphQL endpoint (optional) |
| `HASURA_ADMIN_SECRET` | - | Hasura admin secret (optional) |
| `WEBHOOK_SECRET` | - | Webhook secret for authentication (optional) |
| `JOB_TABLE` | `conversion_jobs` | Job table name (optional) |
| `LO_PROFILE` | `/home/lo/.config/libreoffice/4/user` | LibreOffice profile path |
| `FILE_STORAGE_MODE` | `postgres` | Storage mode (postgres/s3) |

### Docker Compose Configuration

The `docker-compose.yaml` includes:
- Port mapping: `8085:8080`
- Health checks with LibreOffice process monitoring
- Security hardening options
- Resource management

## Development

### Local Development Setup

1. **Install dependencies:**
   ```bash
   pip install fastapi uvicorn python-multipart requests
   ```

2. **Install LibreOffice:**
   ```bash
   # Ubuntu/Debian
   sudo apt-get install libreoffice python3-uno
   
   # macOS
   brew install libreoffice
   ```

3. **Start LibreOffice UNO listener:**
   ```bash
   soffice --headless --nologo --nodefault --norestore \
           --accept="socket,host=localhost,port=2002;urp;" &
   ```

4. **Run the API server:**
   ```bash
   cd libreoffice-worker
   python -m app.main
   ```

### Testing

#### Basic Functionality Test
```bash
python test.py
```

#### Large File Analysis
```bash
python troubleshoot_large_files.py
```

This script helps analyze complex Excel files that might cause conversion issues.

### Adding Custom Fonts

Place font files in the `fonts/` directory. The container will automatically install them during startup.

## Troubleshooting

### Common Issues

1. **LibreOffice UNO Connection Failed**
   - Check if LibreOffice process is running: `ps aux | grep soffice`
   - Verify UNO port is accessible: `netstat -tlnp | grep 2002`
   - Restart the container: `docker-compose restart`

2. **Conversion Timeouts**
   - Large or complex files may take longer to process
   - Check container logs: `docker-compose logs libreoffice-worker`
   - Consider simplifying the Excel file

3. **Memory Issues**
   - Increase container memory limits in docker-compose.yaml
   - Monitor resource usage: `docker stats`

4. **Permission Errors**
   - Ensure proper file permissions
   - Check Docker volume mounts

### Health Check

The service includes comprehensive health monitoring:
```bash
# Check service health
curl http://localhost:8085/health

# Check LibreOffice process
docker exec -it libreoffice-worker pidof soffice.bin
```

### Logs

View service logs:
```bash
# All logs
docker-compose logs

# Follow logs in real-time
docker-compose logs -f libreoffice-worker
```

## Performance Considerations

- **File Size**: Larger files take more time to process
- **Complexity**: Files with charts, images, and macros require more resources
- **Concurrent Requests**: Single LibreOffice instance handles one conversion at a time
- **Memory Usage**: Complex documents may require significant memory

## Security

The service includes several security hardening measures:
- Non-privileged user execution
- Read-only filesystem options
- Security options to prevent privilege escalation
- Temporary file cleanup
- No macro execution during conversion

## Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests if applicable
5. Submit a pull request

## License

This project is licensed under the MIT License - see the LICENSE file for details.

## Support

For issues and questions:
1. Check the troubleshooting section
2. Review container logs
3. Test with simplified Excel files
4. Open an issue with detailed error information

## Acknowledgments

- LibreOffice UNO API for document conversion
- FastAPI for the REST interface
- Docker for containerization
