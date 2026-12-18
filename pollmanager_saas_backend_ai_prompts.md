# SaaS Backend Refactor AI Prompts  
## PollManager Enterprise Backend Evolution

---

# 1. UNIFIED USER IDENTITY REFACTOR

```markdown
You are a senior SaaS backend architect.

I have a Flask multi-tenant SaaS poll management platform with:

- Flask
- SQLAlchemy
- Flask-JWT-Extended
- Service layer architecture
- RBAC decorators
- Organizations
- Subscriptions
- Polls
- Votes
- Candidates
- Voters
- Super Admins

Current architecture problems:

- Separate Admin model
- Separate Voter model
- Candidate linked to voter
- Multiple login systems
- Multiple JWT identity types
- Fragmented authentication
- Duplicate password/session logic

Current reality:
- Candidate is already linked to voter
- Candidate behaves as profile/capability
- But auth system treats candidate as separate identity

Goal:
Refactor the backend into a unified identity architecture WITHOUT rewriting the whole project.

Requirements:

1. Create unified User model
2. Keep Candidate as profile/capability
3. Keep SUPER_ADMIN support
4. Keep organization multi-tenancy
5. Keep service layer architecture
6. Preserve JWT auth
7. Preserve RBAC support
8. Preserve backward compatibility temporarily
9. Keep SQLAlchemy
10. Keep Flask architecture

I need:

1. Final database architecture
2. Migration strategy
3. Updated SQLAlchemy models
4. Relationship refactors
5. JWT identity redesign
6. Auth service refactor
7. Route migration strategy
8. Backward compatibility strategy
9. Risks and mitigations
10. Step-by-step migration plan
11. Updated decorators
12. Updated session/token architecture
13. Updated login flow
14. Updated password reset flow

IMPORTANT:
- Do NOT rewrite entire project
- Refactor incrementally
- Preserve SaaS architecture
- Preserve organization separation
- Preserve existing business logic
- Preserve tests where possible

Output complete production-grade architecture.
```

---

# 2. TENANT ISOLATION MIDDLEWARE

```markdown
You are a SaaS security architect.

I have a Flask multi-tenant backend.

Current architecture:
- Organizations
- Admins
- Voters
- Candidates
- Polls
- JWT auth
- RBAC decorators
- Service layer

Current risk:
Cross-tenant access may be possible.

I need enterprise-grade tenant isolation.

Requirements:

1. Every request must validate organization ownership
2. Prevent IDOR vulnerabilities
3. Prevent cross-tenant access
4. Support SUPER_ADMIN bypass
5. Support organization-scoped admins
6. Support tenant-aware voters/candidates
7. Integrate with Flask-JWT-Extended
8. Integrate with existing decorators
9. Integrate with service layer
10. Work with SQLAlchemy

Design:

1. organization_required decorator
2. current_organization helper
3. tenant-aware base queries
4. organization-aware service patterns
5. organization-aware route patterns
6. middleware lifecycle
7. query filtering strategy
8. secure repository patterns
9. audit logging integration
10. testing strategy

Output production-grade SaaS tenant isolation architecture.
```

---

# 3. ENTERPRISE RBAC + PERMISSION SYSTEM

```markdown
You are an enterprise RBAC architect.

I have a Flask SaaS platform with:

Current:
- role_required decorators
- Permission model
- RolePermission model
- JWT auth

Problem:
Current system is still heavily role-based.

Goal:
Refactor into enterprise-grade permission-based authorization.

Requirements:

1. Keep RBAC support
2. Add permission_required decorators
3. Add granular permissions
4. Add user-level permission overrides
5. Support organization-scoped permissions
6. Support JWT claims
7. Avoid N+1 queries
8. Add caching strategy
9. Preserve service layer
10. Support audit logging

Provide production-ready architecture and code examples.
```

---

# 4. AUTHENTICATION SYSTEM REFACTOR

```markdown
You are a senior identity management architect.

I have a Flask JWT-based SaaS platform.

Current problems:
- Separate admin login
- Separate voter login
- Separate candidate login
- Multiple JWT identity types
- Fragmented password flows

Goal:
Design a unified enterprise authentication architecture.

Requirements:

1. Single /auth/login endpoint
2. Unified JWT identity
3. Unified password reset flow
4. Refresh token rotation
5. Session management
6. Multi-device support
7. JWT revocation
8. Organization-aware auth
9. Candidate as capability/profile
10. SUPER_ADMIN support

Provide production-grade architecture.
```

---

# 5. EVENT-DRIVEN BACKEND ARCHITECTURE

```markdown
You are a distributed systems architect.

I have a Flask SaaS poll platform.

Current problem:
Services directly call:
- mail sending
- audit logging
- webhook dispatching
- notifications

This creates tight coupling.

Goal:
Refactor backend into event-driven architecture.

Requirements:

1. Add domain events
2. Add event dispatcher
3. Decouple services
4. Decouple notifications
5. Decouple webhooks
6. Decouple audit logs
7. Transaction-safe events
8. Async-ready architecture
9. Preserve current service layer
10. Work with Flask + SQLAlchemy

Output enterprise event-driven architecture.
```

---

# 6. CELERY + REDIS + ASYNC INFRASTRUCTURE

```markdown
You are a backend scalability engineer.

I have a Flask SaaS platform.

Current:
- Thread-based mail sending
- Background jobs model exists
- No proper async queue

Goal:
Refactor into production-grade async architecture.

Requirements:

1. Add Celery
2. Add Redis
3. Async mail sending
4. Retry support
5. Scheduled tasks
6. Queue monitoring
7. Transaction-safe jobs
8. Preserve Flask app factory
9. Docker-compatible
10. Production-grade

Output complete async backend architecture.
```

---

# 7. DATABASE REFACTOR + SCALABILITY

```markdown
You are a database scalability architect.

I have a Flask SaaS backend using:
- SQLAlchemy
- MySQL
- Multi-tenant organizations
- Poll system
- Voting system

Goal:
Optimize architecture for scalability and enterprise SaaS usage.

Requirements:

1. Optimize schema design
2. Add indexing strategy
3. Add tenant-aware indexing
4. Improve relationships
5. Improve query performance
6. Avoid N+1 problems
7. Optimize voting queries
8. Optimize result calculations
9. Add archival strategy
10. Add partitioning strategy

Output production SaaS database architecture.
```

---

# 8. API STANDARDIZATION + VERSIONING

```markdown
You are an enterprise API architect.

I have a Flask SaaS backend with:
- JWT auth
- Service layer
- RBAC
- Centralized errors
- Poll APIs

Goal:
Standardize APIs for enterprise-grade frontend/backend integration.

Requirements:

1. Standard response envelope
2. Pagination standard
3. Filtering standard
4. Sorting standard
5. API versioning
6. Correlation IDs
7. OpenAPI generation
8. Swagger support
9. Request validation
10. Response validation

Output production-grade SaaS API architecture.
```

---

# 9. ENTERPRISE LOGGING + OBSERVABILITY

```markdown
You are an observability architect.

I have a Flask SaaS backend.

Current:
- RotatingFileHandler
- Basic logging
- Centralized errors

Goal:
Implement enterprise observability architecture.

Requirements:

1. Structured logging
2. Correlation IDs
3. Request tracing
4. Metrics
5. Audit events
6. Performance monitoring
7. Error monitoring
8. Security event logging
9. Multi-tenant observability
10. Production monitoring

Integrations:
- Sentry
- Prometheus
- Grafana

Output production-ready observability architecture.
```

---

# 10. ENTERPRISE SECURITY HARDENING

```markdown
You are a SaaS security architect.

I have a Flask multi-tenant SaaS backend.

Current:
- JWT auth
- RBAC
- Password setup
- Organizations
- Polls
- Voting system

Goal:
Perform enterprise security hardening.

Requirements:

1. Prevent IDOR
2. Prevent privilege escalation
3. Secure JWT strategy
4. Add refresh token rotation
5. Add brute-force protection
6. Add rate limiting
7. Add CSRF protection
8. Add audit trails
9. Add secure headers
10. Add abuse prevention

Output enterprise-grade security architecture.
```

---

# 11. DOCKER + PRODUCTION DEPLOYMENT

```markdown
You are a DevOps architect.

I have a Flask SaaS backend.

Current:
- Flask app factory
- MySQL
- JWT
- Mail
- Tests

Goal:
Prepare for enterprise production deployment.

Requirements:

1. Dockerize app
2. Add Gunicorn
3. Add NGINX
4. Add Redis
5. Add Celery
6. Add environment separation
7. Add CI/CD
8. Add health checks
9. Add monitoring
10. Add scaling support

Output complete production deployment architecture.
```

---

# 12. BACKEND CLEAN ARCHITECTURE REFACTOR

```markdown
You are a senior software architect.

I have a Flask SaaS backend with:
- Routes
- Services
- Models
- Validators
- Helpers
- Errors
- JWT
- RBAC

Goal:
Refactor into enterprise clean architecture without rewriting everything.

Requirements:

1. Preserve current business logic
2. Preserve tests
3. Preserve Flask
4. Preserve SQLAlchemy
5. Improve maintainability
6. Improve modularity
7. Improve scalability
8. Improve testability
9. Improve separation of concerns
10. Support future microservice migration

Output enterprise-grade clean backend architecture.
```
