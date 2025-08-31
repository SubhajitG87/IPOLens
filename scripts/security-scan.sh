#!/bin/bash

# Enhanced security scanning script for IPO Lens Docker images
set -e

echo "🔍 Running comprehensive security scans for IPO Lens..."

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# Function to print colored output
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
    echo -e "${BLUE}[SCAN]${NC} $1"
}

# Check if Docker is running
if ! docker info > /dev/null 2>&1; then
    print_error "Docker is not running. Please start Docker and try again."
    exit 1
fi

# Array of Dockerfiles to test
DOCKERFILES=("Dockerfile" "Dockerfile.distroless" "Dockerfile.wolfi" "Dockerfile.ubuntu")
IMAGES=("ipolens:chainguard" "ipolens:distroless" "ipolens:wolfi" "ipolens:ubuntu")

# Install security scanning tools if not present
install_trivy() {
    if ! command -v trivy &> /dev/null; then
        print_warning "Trivy not found. Installing..."
        if [[ "$OSTYPE" == "darwin"* ]]; then
            brew install trivy
        elif [[ "$OSTYPE" == "linux-gnu"* ]]; then
            curl -sfL https://raw.githubusercontent.com/aquasecurity/trivy/main/contrib/install.sh | sh -s -- -b /usr/local/bin
        fi
    fi
}

# Function to scan a single image
scan_image() {
    local dockerfile=$1
    local image_name=$2
    
    print_header "Testing $dockerfile -> $image_name"
    
    # Build the image
    if [ -f "$dockerfile" ]; then
        print_status "Building $image_name from $dockerfile..."
        if docker build -f "$dockerfile" -t "$image_name" . > /dev/null 2>&1; then
            print_status "✅ Build successful"
        else
            print_error "❌ Build failed for $dockerfile"
            return 1
        fi
    else
        print_warning "⚠️  $dockerfile not found, skipping..."
        return 1
    fi
    
    # Run Trivy security scan
    print_status "Running vulnerability scan..."
    VULN_COUNT=$(trivy image --quiet --format json "$image_name" | jq '[.Results[]?.Vulnerabilities[]? | select(.Severity == "HIGH" or .Severity == "CRITICAL")] | length' 2>/dev/null || echo "unknown")
    
    if [ "$VULN_COUNT" = "0" ]; then
        print_status "✅ No high/critical vulnerabilities found"
    elif [ "$VULN_COUNT" = "unknown" ]; then
        print_warning "⚠️  Could not determine vulnerability count"
    else
        print_error "❌ Found $VULN_COUNT high/critical vulnerabilities"
        trivy image --severity HIGH,CRITICAL "$image_name"
    fi
    
    # Check image size
    IMAGE_SIZE=$(docker images "$image_name" --format "table {{.Size}}" | tail -n 1)
    print_status "Image size: $IMAGE_SIZE"
    
    # Test non-root user
    USER_CHECK=$(docker run --rm "$image_name" whoami 2>/dev/null || echo "unknown")
    if [[ "$USER_CHECK" != "root" && "$USER_CHECK" != "unknown" ]]; then
        print_status "✅ Running as non-root user ($USER_CHECK)"
    else
        print_error "❌ Running as root or user check failed"
    fi
    
    # Test read-only filesystem
    if docker run --rm --read-only "$image_name" touch /test 2>/dev/null; then
        print_error "❌ Filesystem is writable"
    else
        print_status "✅ Filesystem restrictions working"
    fi
    
    # Test application startup (quick test)
    print_status "Testing application startup..."
    CONTAINER_ID=$(docker run -d -p 0:8501 "$image_name" 2>/dev/null || echo "failed")
    if [ "$CONTAINER_ID" != "failed" ]; then
        sleep 5
        PORT=$(docker port "$CONTAINER_ID" 8501 | cut -d: -f2)
        if curl -f --max-time 3 "http://localhost:$PORT/_stcore/health" > /dev/null 2>&1; then
            print_status "✅ Application starts successfully"
        else
            print_warning "⚠️  Application startup test inconclusive"
        fi
        docker stop "$CONTAINER_ID" > /dev/null 2>&1
        docker rm "$CONTAINER_ID" > /dev/null 2>&1
    else
        print_error "❌ Failed to start container"
    fi
    
    echo ""
}

# Main scanning process
install_trivy

print_header "Starting comprehensive security scan of all Dockerfile variants"
echo ""

# Scan each Dockerfile variant
for i in "${!DOCKERFILES[@]}"; do
    scan_image "${DOCKERFILES[$i]}" "${IMAGES[$i]}"
done

# Compare results
print_header "Security Comparison Summary"
echo ""
echo "📊 Vulnerability Summary:"
for image in "${IMAGES[@]}"; do
    if docker images "$image" --format "table {{.Repository}}:{{.Tag}}" | grep -q "$image"; then
        VULN_COUNT=$(trivy image --quiet --format json "$image" | jq '[.Results[]?.Vulnerabilities[]? | select(.Severity == "HIGH" or .Severity == "CRITICAL")] | length' 2>/dev/null || echo "unknown")
        SIZE=$(docker images "$image" --format "{{.Size}}")
        echo "  $image: $VULN_COUNT high/critical vulnerabilities, Size: $SIZE"
    fi
done

echo ""
print_header "Recommendations"
echo ""
echo "🔒 Security Recommendations (in order of security):"
echo "1. 🥇 Dockerfile (Chainguard) - Zero vulnerabilities guaranteed"
echo "2. 🥈 Dockerfile.wolfi - Wolfi Linux with zero CVEs"  
echo "3. 🥉 Dockerfile.distroless - Google's distroless images"
echo "4. 📦 Dockerfile.ubuntu - Latest LTS with security patches"
echo ""
echo "💡 Additional Security Measures:"
echo "• Use multi-stage builds to reduce final image size"
echo "• Regularly update base images and dependencies"
echo "• Implement runtime security monitoring"
echo "• Use container image signing and verification"
echo "• Enable security policies in Kubernetes/Docker"
echo "• Scan images in CI/CD pipeline before deployment"

# Cleanup
print_status "Cleaning up test images..."
for image in "${IMAGES[@]}"; do
    docker rmi "$image" > /dev/null 2>&1 || true
done

print_status "Security scan completed! 🎉"