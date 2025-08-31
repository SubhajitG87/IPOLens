#!/bin/bash

# Secure build script for IPO Lens
set -e

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m'

print_status() {
    echo -e "${GREEN}[INFO]${NC} $1"
}

print_warning() {
    echo -e "${YELLOW}[WARNING]${NC} $1"
}

print_error() {
    echo -e "${RED}[ERROR]${NC} $1"
}

print_header() {
    echo -e "${BLUE}[BUILD]${NC} $1"
}

# Function to display help
show_help() {
    echo "IPO Lens Secure Build Script"
    echo ""
    echo "Usage: $0 [OPTIONS]"
    echo ""
    echo "Options:"
    echo "  -t, --type TYPE     Build type: distroless, chainguard, ubuntu, alpine (default: distroless)"
    echo "  -n, --name NAME     Image name (default: ipolens)"
    echo "  -s, --scan          Run security scan after build"
    echo "  -p, --push          Push to registry after build"
    echo "  -h, --help          Show this help message"
    echo ""
    echo "Build Types:"
    echo "  chainguard          Chainguard's zero-vulnerability image (RECOMMENDED)"
    echo "  wolfi              Wolfi Linux with zero CVEs"
    echo "  distroless         Google's distroless image"
    echo "  ubuntu             Ubuntu LTS with security patches"
    echo ""
    echo "Examples:"
    echo "  $0 --type distroless --scan"
    echo "  $0 -t chainguard -n myapp/ipolens -s"
    echo "  $0 --type ubuntu --name ipolens:secure --push"
}

# Default values
BUILD_TYPE="chainguard"
IMAGE_NAME="ipolens"
RUN_SCAN=false
PUSH_IMAGE=false

# Parse command line arguments
while [[ $# -gt 0 ]]; do
    case $1 in
        -t|--type)
            BUILD_TYPE="$2"
            shift 2
            ;;
        -n|--name)
            IMAGE_NAME="$2"
            shift 2
            ;;
        -s|--scan)
            RUN_SCAN=true
            shift
            ;;
        -p|--push)
            PUSH_IMAGE=true
            shift
            ;;
        -h|--help)
            show_help
            exit 0
            ;;
        *)
            print_error "Unknown option: $1"
            show_help
            exit 1
            ;;
    esac
done

# Validate build type and set Dockerfile
case $BUILD_TYPE in
    chainguard)
        DOCKERFILE="Dockerfile"
        ;;
    wolfi)
        DOCKERFILE="Dockerfile.wolfi"
        ;;
    distroless)
        DOCKERFILE="Dockerfile.distroless"
        ;;
    ubuntu)
        DOCKERFILE="Dockerfile.ubuntu"
        ;;
    *)
        print_error "Invalid build type: $BUILD_TYPE"
        print_error "Valid types: chainguard, wolfi, distroless, ubuntu"
        exit 1
        ;;
esac

# Check if Dockerfile exists
if [ ! -f "$DOCKERFILE" ]; then
    print_error "Dockerfile not found: $DOCKERFILE"
    exit 1
fi

# Check if Docker is running
if ! docker info > /dev/null 2>&1; then
    print_error "Docker is not running. Please start Docker and try again."
    exit 1
fi

# Build the image
print_header "Building secure IPO Lens image"
print_status "Build type: $BUILD_TYPE"
print_status "Dockerfile: $DOCKERFILE"
print_status "Image name: $IMAGE_NAME:$BUILD_TYPE"
echo ""

print_status "Starting build..."
if docker build -f "$DOCKERFILE" -t "$IMAGE_NAME:$BUILD_TYPE" .; then
    print_status "✅ Build completed successfully!"
    
    # Display image information
    IMAGE_SIZE=$(docker images "$IMAGE_NAME:$BUILD_TYPE" --format "{{.Size}}")
    print_status "Image size: $IMAGE_SIZE"
    
    # Tag as latest if it's the chainguard build (most secure)
    if [ "$BUILD_TYPE" = "chainguard" ]; then
        docker tag "$IMAGE_NAME:$BUILD_TYPE" "$IMAGE_NAME:latest"
        print_status "Tagged as $IMAGE_NAME:latest"
    fi
    
else
    print_error "❌ Build failed!"
    exit 1
fi

# Run security scan if requested
if [ "$RUN_SCAN" = true ]; then
    print_header "Running security scan"
    
    if command -v trivy &> /dev/null; then
        print_status "Scanning for vulnerabilities..."
        VULN_COUNT=$(trivy image --quiet --format json "$IMAGE_NAME:$BUILD_TYPE" | jq '[.Results[]?.Vulnerabilities[]? | select(.Severity == "HIGH" or .Severity == "CRITICAL")] | length' 2>/dev/null || echo "unknown")
        
        if [ "$VULN_COUNT" = "0" ]; then
            print_status "✅ No high/critical vulnerabilities found"
        elif [ "$VULN_COUNT" = "unknown" ]; then
            print_warning "⚠️  Could not determine vulnerability count"
        else
            print_warning "⚠️  Found $VULN_COUNT high/critical vulnerabilities"
            trivy image --severity HIGH,CRITICAL "$IMAGE_NAME:$BUILD_TYPE"
        fi
    else
        print_warning "Trivy not installed. Install with: brew install trivy"
    fi
fi

# Push to registry if requested
if [ "$PUSH_IMAGE" = true ]; then
    print_header "Pushing to registry"
    print_status "Pushing $IMAGE_NAME:$BUILD_TYPE..."
    
    if docker push "$IMAGE_NAME:$BUILD_TYPE"; then
        print_status "✅ Push completed successfully!"
        
        if [ "$BUILD_TYPE" = "distroless" ] && docker images "$IMAGE_NAME:latest" --format "{{.Repository}}:{{.Tag}}" | grep -q "$IMAGE_NAME:latest"; then
            docker push "$IMAGE_NAME:latest"
            print_status "✅ Also pushed $IMAGE_NAME:latest"
        fi
    else
        print_error "❌ Push failed!"
        exit 1
    fi
fi

# Display usage instructions
echo ""
print_header "Usage Instructions"
echo ""
echo "🚀 Run the container:"
echo "  docker run -p 8501:8501 $IMAGE_NAME:$BUILD_TYPE"
echo ""
echo "🔒 Run with security options:"
echo "  docker run -p 8501:8501 \\"
echo "    --read-only \\"
echo "    --tmpfs /tmp \\"
echo "    --security-opt no-new-privileges:true \\"
echo "    --cap-drop ALL \\"
echo "    $IMAGE_NAME:$BUILD_TYPE"
echo ""
echo "🐳 Use with docker-compose:"
echo "  Update docker-compose.yml to use: $IMAGE_NAME:$BUILD_TYPE"
echo ""

print_status "Build process completed! 🎉"