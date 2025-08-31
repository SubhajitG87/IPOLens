# Security Policy

## 🔒 Security Overview

IPO Lens takes security seriously. This document outlines our security practices, vulnerability reporting process, and deployment recommendations.

## 🛡️ Security Features

### Container Security
- **Non-root execution**: Application runs as unprivileged user (UID 1001)
- **Minimal base image**: Alpine Linux with minimal packages
- **Multi-stage builds**: Separate build and runtime environments
- **Read-only filesystem**: Container filesystem is read-only
- **No new privileges**: Prevents privilege escalation
- **Capability dropping**: Removes unnecessary Linux capabilities
- **Resource limits**: CPU and memory constraints

### Application Security
- **XSRF Protection**: Cross-site request forgery protection enabled
- **CORS Disabled**: Cross-origin requests disabled by default
- **Input validation**: Pydantic models for data validation
- **Secure headers**: Security headers in HTTP responses
- **Request timeouts**: Network request timeouts to prevent DoS
- **Rate limiting**: Built-in retry mechanisms with exponential backoff

### Data Security
- **No sensitive data storage**: No persistent sensitive data
- **Encrypted connections**: HTTPS for external API calls
- **Cache isolation**: User-specific cache directories
- **Temporary data cleanup**: Automatic cleanup of temporary files

## 🚨 Vulnerability Reporting

### Reporting Security Issues
If you discover a security vulnerability, please report it responsibly:

1. **DO NOT** create a public GitHub issue
2. Email security issues to: `security@ipolens.com`
3. Include detailed information about the vulnerability
4. Provide steps to reproduce if possible

### Response Timeline
- **Initial response**: Within 24 hours
- **Vulnerability assessment**: Within 72 hours  
- **Fix development**: Within 7 days for critical issues
- **Public disclosure**: After fix is deployed and tested

### Scope
Security vulnerabilities in scope:
- Authentication bypass
- Remote code execution
- SQL injection
- Cross-site scripting (XSS)
- Cross-site request forgery (CSRF)
- Server-side request forgery (SSRF)
- Information disclosure
- Privilege escalation

Out of scope:
- Social engineering attacks
- Physical security issues
- DoS attacks requiring excessive resources
- Issues in third-party dependencies (report to respective maintainers)

## 🔧 Secure Deployment

### Zero-Vulnerability Deployment (Recommended)

#### 1. Build with Maximum Security
```bash
# Chainguard images - Zero CVEs guaranteed (RECOMMENDED)
docker build -t ipolens:secure .

# Or use the automated build script
./scripts/build-secure.sh --type chainguard --scan

# Alternative secure options
docker build -f Dockerfile.distroless -t ipolens:distroless .
docker build -f Dockerfile.wolfi -t ipolens:wolfi .
```

#### 2. Run with Security Options
```bash
docker run -d \
  --name ipolens \
  --read-only \
  --tmpfs /tmp \
  --security-opt no-new-privileges:true \
  --cap-drop ALL \
  --cap-add NET_BIND_SERVICE \
  -p 127.0.0.1:8501:8501 \
  ipolens:secure
```

#### 3. Use Docker Compose Security
```yaml
services:
  ipolens:
    security_opt:
      - no-new-privileges:true
    read_only: true
    cap_drop:
      - ALL
    cap_add:
      - NET_BIND_SERVICE
```

### Kubernetes Security

#### 1. Security Context
```yaml
apiVersion: v1
kind: Pod
spec:
  securityContext:
    runAsNonRoot: true
    runAsUser: 1001
    runAsGroup: 1001
    fsGroup: 1001
  containers:
  - name: ipolens
    securityContext:
      allowPrivilegeEscalation: false
      readOnlyRootFilesystem: true
      capabilities:
        drop:
        - ALL
        add:
        - NET_BIND_SERVICE
```

#### 2. Network Policies
```yaml
apiVersion: networking.k8s.io/v1
kind: NetworkPolicy
metadata:
  name: ipolens-netpol
spec:
  podSelector:
    matchLabels:
      app: ipolens
  policyTypes:
  - Ingress
  - Egress
  ingress:
  - from:
    - podSelector:
        matchLabels:
          app: nginx-ingress
    ports:
    - protocol: TCP
      port: 8501
  egress:
  - to: []
    ports:
    - protocol: TCP
      port: 443  # HTTPS only
```

### Production Security Checklist

#### Infrastructure
- [ ] Use HTTPS/TLS encryption
- [ ] Implement Web Application Firewall (WAF)
- [ ] Set up DDoS protection
- [ ] Configure proper logging and monitoring
- [ ] Use secrets management (Vault, K8s secrets)
- [ ] Implement network segmentation
- [ ] Regular security updates and patches

#### Application
- [ ] Enable all security headers
- [ ] Implement rate limiting
- [ ] Use secure session management
- [ ] Validate all inputs
- [ ] Sanitize outputs
- [ ] Log security events
- [ ] Regular dependency updates

#### Monitoring
- [ ] Set up security monitoring
- [ ] Configure alerting for suspicious activities
- [ ] Implement log analysis
- [ ] Monitor resource usage
- [ ] Track failed authentication attempts

## 🔍 Security Scanning

### Automated Scanning
Run our security scan script:
```bash
./scripts/security-scan.sh
```

### Manual Security Testing

#### 1. Container Scanning
```bash
# Install Trivy
brew install trivy  # macOS
# or
sudo apt-get install trivy  # Ubuntu

# Scan image
trivy image ipolens:latest
```

#### 2. Dependency Scanning
```bash
# Install safety
pip install safety

# Scan Python dependencies
safety check -r requirements.txt
```

#### 3. Code Security Analysis
```bash
# Install bandit
pip install bandit

# Scan Python code
bandit -r ipolens/
```

## 🔐 Security Configuration

### Environment Variables
```bash
# Security-related environment variables
export STREAMLIT_SERVER_ENABLE_CORS=false
export STREAMLIT_SERVER_ENABLE_XSRF_PROTECTION=true
export LOG_LEVEL=INFO
```

### Streamlit Security Settings
```toml
# .streamlit/config.toml
[server]
enableCORS = false
enableXsrfProtection = true
headless = true
```

## 📋 Security Compliance

IPO Lens follows industry security standards:
- **OWASP Top 10**: Web application security
- **CIS Docker Benchmark**: Container security
- **NIST Cybersecurity Framework**: Security controls
- **Zero-vulnerability deployment**: Chainguard images

## 🔄 Security Updates

### Update Schedule
- **Critical vulnerabilities**: Immediate patches
- **High severity**: Within 7 days
- **Medium severity**: Within 30 days
- **Low severity**: Next regular release

### Notification Channels
- GitHub Security Advisories
- Release notes
- Security mailing list
- Docker Hub automated builds

## 📞 Security Contact

For security-related inquiries:
- **Email**: security@ipolens.com
- **PGP Key**: Available on request
- **Response Time**: 24 hours for critical issues

## 🏆 Security Recognition

We appreciate security researchers who help improve IPO Lens security:
- Responsible disclosure recognition
- Security hall of fame
- Contribution acknowledgments

---

**Last Updated**: January 31, 2025  
**Version**: 1.0.0