# Database Design & Security

## Entity Relationship Diagram (ERD)

```mermaid
erDiagram
    USERS ||--o{ JOURNAL_ENTRIES : has
    USERS ||--o{ AGENT_INTERACTIONS : has
    USERS ||--o| ASTROLOGY_CHARTS : has
    USERS ||--o| NUMEROLOGY_REPORTS : has
    ANCIENT_WISDOM ||--o{ AGENT_INTERACTIONS : used_in
    
    USERS {
        uuid id PK
        text email
        text full_name
        timestamp birth_date
        text birth_place
        text birth_timezone
        timestamp created_at
        timestamp updated_at
    }
    
    JOURNAL_ENTRIES {
        uuid id PK
        uuid user_id FK
        text content
        bytea encrypted_content
        float sentiment_score
        text emotion_type
        timestamp created_at
        timestamp updated_at
    }
    
    ASTROLOGY_CHARTS {
        uuid id PK
        uuid user_id FK
        text sun_sign
        text moon_sign
        text rising_sign
        jsonb planetary_positions
        jsonb aspects
        timestamp created_at
        timestamp updated_at
    }
    
    NUMEROLOGY_REPORTS {
        uuid id PK
        uuid user_id FK
        integer life_path_number
        integer destiny_number
        integer soul_urge_number
        integer personality_number
        timestamp created_at
        timestamp updated_at
    }
    
    AGENT_INTERACTIONS {
        uuid id PK
        uuid user_id FK
        agent_type agent_type
        text query_text
        text response_text
        jsonb metadata
        timestamp created_at
    }
    
    ANCIENT_WISDOM {
        uuid id PK
        text title
        text content
        text source
        text[] tags
        vector(1536) embedding
        timestamp created_at
        timestamp updated_at
    }
```

## Encryption Policy

### Data at Rest Encryption

1. **Supabase Encryption**
   - All data stored in Supabase is encrypted at rest using AES-256 encryption
   - Database backups are encrypted with the same standard

2. **Client-Side Encryption**
   - Sensitive user data (journal entries, personal information) is encrypted client-side before being sent to the database
   - Encryption is performed using the `age` encryption tool with X25519 key pairs
   - Each user has a unique encryption key derived from their authentication credentials

### Data in Transit

1. **TLS/SSL**
   - All communications between clients and the API are encrypted using TLS 1.3
   - HSTS (HTTP Strict Transport Security) is enforced

2. **Database Connections**
   - All database connections use SSL/TLS encryption
   - Connection strings include `sslmode=require`

### Key Management

1. **Encryption Keys**
   - Master encryption keys are stored in AWS KMS (Key Management Service)
   - Key rotation is performed every 90 days
   - Key access is logged and monitored

2. **Environment Variables**
   - Sensitive configuration is stored in environment variables
   - Never committed to version control
   - Managed through deployment platforms' secret management systems

### Row Level Security (RLS)

1. **Authentication**
   - All tables have RLS enabled by default
   - Users can only access their own data through policies
   - Service role keys are strictly controlled and only used server-side

2. **Policy Examples**
   - Users can only view their own journal entries
   - Users can only update their own profile
   - No direct table access is allowed from client applications

### Data Retention

1. **Journal Entries**
   - Retained indefinitely unless deleted by the user
   - Automatic backup retention period: 30 days

2. **Analytics Data**
   - Aggregated after 90 days
   - Personally identifiable information is removed after 1 year

### Audit Logging

1. **Database Operations**
   - All sensitive operations are logged
   - Logs include: user ID, timestamp, operation type, and affected records
   - Logs are retained for 1 year

2. **Access Monitoring**
   - Failed login attempts are logged and monitored
   - Suspicious activity triggers alerts

## Security Best Practices

1. **Principle of Least Privilege**
   - Database users have minimal required permissions
   - Separate roles for different application components

2. **Regular Audits**
   - Quarterly security audits
   - Penetration testing before major releases

3. **Compliance**
   - GDPR compliance for EU users
   - CCPA compliance for California residents
   - Regular compliance audits

## Backup Strategy

1. **Automated Backups**
   - Daily backups with 30-day retention
   - Point-in-time recovery (PITR) with 7-day window

2. **Disaster Recovery**
   - Cross-region replication for critical data
   - Regular disaster recovery drills

## Implementation Notes

### Encryption Implementation

```python
# Example of client-side encryption using age
import age
import json
from typing import Dict, Any

def encrypt_data(data: Dict[str, Any], public_key: str) -> bytes:
    """Encrypt sensitive data using age encryption."""
    recipients = age.X25519Recipient.from_public_key(public_key)
    encrypted_data = age.encrypt(recipients, json.dumps(data).encode())
    return encrypted_data

def decrypt_data(encrypted_data: bytes, private_key: str) -> Dict[str, Any]:
    """Decrypt data using age encryption."""
    identity = age.X25519Identity.from_private_key(private_key)
    decrypted_data = age.decrypt(encrypted_data, identity)
    return json.loads(decrypted_data.decode())
```

### RLS Policy Example

```sql
-- Example RLS policy for journal entries
CREATE POLICY "Users can view their own journal entries"
ON public.journal_entries
FOR SELECT
USING (auth.uid() = user_id);

CREATE POLICY "Users can insert their own journal entries"
ON public.journal_entries
FOR INSERT
WITH CHECK (auth.uid() = user_id);
```

## Monitoring and Alerts

1. **Database Performance**
   - Query performance monitoring
   - Connection pool usage
   - Disk space monitoring

2. **Security Alerts**
   - Multiple failed login attempts
   - Unusual access patterns
   - Policy violations

## Backup and Recovery

1. **Automated Backups**
   - Daily full backups
   - Transaction log backups every 15 minutes

2. **Recovery Procedures**
   - Documented recovery procedures
   - Regular recovery testing
   - Point-in-time recovery capability
