# Contributing to IPO Lens

Thank you for your interest in contributing to IPO Lens! This document provides guidelines and information for contributors.

## 🚀 Getting Started

### Prerequisites
- Python 3.8 or higher
- Git
- Virtual environment tool (venv, conda, etc.)

### Development Setup

1. **Fork and Clone**
   ```bash
   git clone https://github.com/your-username/ipolens.git
   cd ipolens
   ```

2. **Create Virtual Environment**
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

3. **Install Dependencies**
   ```bash
   pip install -r requirements.txt
   pip install -r requirements-dev.txt
   ```

4. **Install Pre-commit Hooks**
   ```bash
   pre-commit install
   ```

5. **Run Tests**
   ```bash
   pytest
   ```

## 🛠️ Development Workflow

### Code Style
We use several tools to maintain code quality:

- **Black**: Code formatting
- **Flake8**: Linting
- **MyPy**: Type checking
- **isort**: Import sorting

Run all checks:
```bash
black .
flake8 ipolens/
mypy ipolens/
isort .
```

### Testing
- Write tests for all new functionality
- Maintain test coverage above 80%
- Use descriptive test names
- Include both positive and negative test cases

```bash
# Run tests
pytest

# Run with coverage
pytest --cov=ipolens --cov-report=html

# Run specific test file
pytest tests/test_analytics.py -v
```

### Commit Messages
Follow conventional commit format:
```
type(scope): description

[optional body]

[optional footer]
```

Types:
- `feat`: New feature
- `fix`: Bug fix
- `docs`: Documentation changes
- `style`: Code style changes
- `refactor`: Code refactoring
- `test`: Test changes
- `chore`: Build/tooling changes

Examples:
```
feat(api): add new IPO recommendation algorithm
fix(fetcher): handle network timeout errors
docs(readme): update installation instructions
```

## 📝 Pull Request Process

1. **Create Feature Branch**
   ```bash
   git checkout -b feature/your-feature-name
   ```

2. **Make Changes**
   - Write code following our style guidelines
   - Add tests for new functionality
   - Update documentation if needed

3. **Test Your Changes**
   ```bash
   pytest
   black --check .
   flake8 ipolens/
   mypy ipolens/
   ```

4. **Commit Changes**
   ```bash
   git add .
   git commit -m "feat: add your feature description"
   ```

5. **Push and Create PR**
   ```bash
   git push origin feature/your-feature-name
   ```
   Then create a pull request on GitHub.

### PR Requirements
- [ ] All tests pass
- [ ] Code coverage maintained
- [ ] Documentation updated
- [ ] Pre-commit hooks pass
- [ ] Descriptive PR title and description
- [ ] Link to related issues

## 🐛 Bug Reports

When reporting bugs, please include:

1. **Environment Information**
   - Python version
   - Operating system
   - IPO Lens version

2. **Steps to Reproduce**
   - Clear, numbered steps
   - Expected vs actual behavior
   - Error messages/logs

3. **Minimal Example**
   - Code snippet that reproduces the issue
   - Sample data if applicable

## 💡 Feature Requests

For new features:

1. **Check Existing Issues**
   - Search for similar requests
   - Comment on existing issues if relevant

2. **Provide Context**
   - Use case description
   - Expected behavior
   - Alternative solutions considered

3. **Implementation Ideas**
   - Technical approach (if you have ideas)
   - Potential challenges
   - Breaking changes

## 🏗️ Architecture Guidelines

### Code Organization
```
ipolens/
├── __init__.py          # Package initialization
├── config.py           # Configuration settings
├── models.py           # Data models (Pydantic)
├── cli.py             # Command-line interface
├── analysis/          # Analysis modules
│   ├── analytics.py   # Statistical analysis
│   └── recommender.py # Recommendation engine
└── data_fetcher/      # Data fetching modules
    └── calendar.py    # IPO data fetchers
```

### Design Principles
- **Separation of Concerns**: Each module has a single responsibility
- **Dependency Injection**: Use configuration for external dependencies
- **Error Handling**: Graceful degradation and informative error messages
- **Logging**: Comprehensive logging for debugging
- **Type Hints**: Use type hints for better code documentation

### Adding New Data Sources

1. **Create Fetcher Function**
   ```python
   @retry(stop=stop_after_attempt(MAX_RETRIES))
   def fetch_new_source_ipos() -> List[IPO]:
       # Implementation
       pass
   ```

2. **Update get_ipos Function**
   ```python
   if source in ("new_source", "all"):
       try:
           new_ipos = fetch_new_source_ipos()
           results.extend(new_ipos)
           logger.info(f"Fetched {len(new_ipos)} IPOs from New Source")
       except Exception as e:
           logger.warning(f"Failed to fetch New Source IPOs: {e}")
   ```

3. **Add Tests**
   ```python
   def test_fetch_new_source():
       # Test implementation
       pass
   ```

### Adding New Analysis Features

1. **Extend IPO Model** (if needed)
   ```python
   class IPO(BaseModel):
       # existing fields...
       new_field: Optional[str] = None
   ```

2. **Update Recommender Logic**
   ```python
   def analyze_ipos(ipos: List[IPO]) -> List[IPO]:
       for ipo in ipos:
           # existing logic...
           # new analysis logic
       return ipos
   ```

3. **Add Analytics Functions**
   ```python
   def new_analysis_function(ipos: List[IPO]) -> Dict:
       # Implementation
       pass
   ```

## 📚 Documentation

### Code Documentation
- Use docstrings for all public functions/classes
- Follow Google docstring format
- Include type hints
- Document complex algorithms

Example:
```python
def analyze_ipos(ipos: List[IPO]) -> List[IPO]:
    """Analyze IPOs and provide recommendations.
    
    Args:
        ipos: List of IPO objects to analyze
        
    Returns:
        List of IPO objects with recommendations added
        
    Raises:
        ValueError: If ipos list is None
    """
```

### README Updates
- Update feature lists
- Add new CLI options
- Include new configuration options
- Update examples

## 🤝 Community Guidelines

### Code of Conduct
- Be respectful and inclusive
- Provide constructive feedback
- Help newcomers
- Focus on the code, not the person

### Communication
- Use GitHub issues for bug reports and feature requests
- Use GitHub discussions for questions and ideas
- Be clear and concise in communications
- Provide context and examples

## 🏷️ Release Process

### Version Numbering
We follow Semantic Versioning (SemVer):
- `MAJOR.MINOR.PATCH`
- Major: Breaking changes
- Minor: New features (backward compatible)
- Patch: Bug fixes

### Release Checklist
- [ ] All tests pass
- [ ] Documentation updated
- [ ] Version number bumped
- [ ] Changelog updated
- [ ] Git tag created
- [ ] GitHub release created

## ❓ Questions?

If you have questions about contributing:

1. Check existing documentation
2. Search GitHub issues
3. Create a new issue with the "question" label
4. Join our discussions

Thank you for contributing to IPO Lens! 🚀