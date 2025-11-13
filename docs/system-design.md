# Travel Buddy – System Design

## High-Level Architecture

```mermaid
graph LR
    subgraph Client
        A[Web UI\n(React/Bootstrap)]
    end

    subgraph Cloud Hosting
        B[Django App\n(ASGI + Channels)]
        C[Static Assets CDN]
    end

    subgraph Data Layer
        D[(MySQL Database)]
        E[(Redis Cache)]
    end

    subgraph External Services
        F[Email/OTP Provider]
        G[Object Storage\n(e.g., S3)]
    end

    A -- HTTPS REST --> B
    A -- WebSocket --> B
    B -- ORM --> D
    B -- Cache --> E
    B -- Email/OTP --> F
    B -- Media Upload --> G
    B -- Collectstatic --> C
```

## Entity Relationship Diagram (ERD)

```mermaid
erDiagram
    USER ||--o{ TRIP : posts
    USER ||--o{ GROUP : owns
    USER ||--o{ GROUP_MEMBERSHIP : member
    USER ||--o{ MESSAGE : sends
    USER ||--o{ REVIEW : writes
    USER ||--o{ REVIEW : receives
    USER ||--o{ NOTIFICATION : receives
    USER ||--o{ ADMIN_LOG : actor
    USER ||--o{ OTP_TOKEN : verifies

    TRIP ||--o{ GROUP : organizes
    TRIP ||--o{ TRIP_INTEREST : tags
    TRIP ||--o{ TRIP_REQUEST : requests

    GROUP ||--o{ MESSAGE : contains
    GROUP ||--o{ GROUP_MEMBERSHIP : has
    GROUP ||--o{ REVIEW : context

    MESSAGE ||--o{ MESSAGE_RECIPIENT : delivered_to

    REVIEW ||--o{ ADMIN_LOG : moderation
```

## Data Flow Diagrams

### Registration & Verification

```mermaid
flowchart LR
    U[Traveler] -->|Submit form| FE[Frontend]
    FE -->|POST /auth/register| API[Auth Service]
    API --> DB[(MySQL)]
    API --> OTP[OTP Provider]
    OTP -->|Code| U
    U -->|Verify| FE
    FE -->|POST /auth/verify| API
    API --> DB
    API -->|JWT| FE
```

### Trip Matching

```mermaid
flowchart LR
    U[Traveler] --> FE[Trip Finder]
    FE -->|Filters| API[Trip Service]
    API --> DB[(MySQL)]
    API --> CACHE[(Redis)]
    API --> FE
    FE -->|Display matches| U
    U -->|Join request| FE
    FE -->|POST /trip-requests| API
    API --> DB
    API --> NOTIF[Notification Service]
    NOTIF -->|Push| FE
```

### Group Chat

```mermaid
flowchart LR
    U1[Member] --> FE[Chat UI]
    FE -->|WebSocket| WS[Channels Layer]
    WS --> AUTH[Auth Middleware]
    AUTH --> DB[(MySQL)]
    WS --> MSG[Message Service]
    MSG --> DB
    MSG --> NOTIF[Notification Service]
    WS --> FE2[Other Members]
    NOTIF --> FE2
```

### Admin Moderation

```mermaid
flowchart LR
    ADMIN[Admin] --> DASH[Admin UI]
    DASH -->|GET metrics| API[Admin Service]
    API --> DB[(MySQL)]
    DASH -->|POST action| API
    API --> LOG[AdminLog]
    LOG --> DB
    API --> NOTIF[Notification Service]
    NOTIF --> DASH
```

