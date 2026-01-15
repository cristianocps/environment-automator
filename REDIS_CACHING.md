# Redis Caching Implementation

## Overview

Redis caching has been implemented to improve API performance and reduce database load. The caching layer is transparent and automatically manages cache invalidation.

## Architecture

### Components

1. **Redis Server** (redis:7-alpine in Docker)
   - Port: 6379
   - Persistent storage with AOF (Append-Only File)
   - Health checks enabled

2. **Cache Client** (`app/cache.py`)
   - Singleton Redis connection
   - Pickle-based serialization for Python objects
   - Automatic key generation and management

3. **Caching Strategy**
   - Read-through cache (check cache first, then database)
   - Write-through invalidation (clear cache on updates)
   - TTL-based expiration

## Cache Keys

### Key Patterns

```
software:list:{page}:{per_page}:{category}:{platform}    # Software list
software:search:{q}:{category}:{platform}:{page}         # Search results
software:categories                                       # Categories list
software:tags                                            # Tags list
software:detail:{software_id}                            # Software details
software:methods:{software_id}:{platform}                # Installation methods
```

### TTL (Time To Live)

| Endpoint | TTL | Reason |
|----------|-----|--------|
| Software List | 5 minutes | Frequently accessed, moderate change rate |
| Software Search | 5 minutes | User-specific queries, good hit rate |
| Categories | 30 minutes | Rarely changes, low memory footprint |
| Tags | 30 minutes | Rarely changes, low memory footprint |
| Software Details | 10 minutes | Moderate access, curated content stable |
| Installation Methods | 10 minutes | Rarely changes, platform-specific |

## Cached Endpoints

### Read Operations (Cached)

✅ `GET /api/v1/software` - List curated software (5 min)
✅ `GET /api/v1/software/search` - Search software (5 min)
✅ `GET /api/v1/software/categories` - List categories (30 min)
✅ `GET /api/v1/software/tags` - List tags (30 min)
✅ `GET /api/v1/software/{id}` - Get software details (10 min, curated only)
✅ `GET /api/v1/software/{id}/methods` - Get installation methods (10 min)

### Write Operations (Cache Invalidation)

🔄 `POST /api/v1/software/custom` - Create custom software
🔄 `PUT /api/v1/software/custom/{id}` - Update custom software
   - Invalidates: `software:detail:{id}`, `software:methods:{id}:*`
🔄 `DELETE /api/v1/software/custom/{id}` - Delete custom software
   - Invalidates: `software:detail:{id}`, `software:methods:{id}:*`
🔄 `POST /api/v1/software/{id}/methods` - Add installation method
   - Invalidates: `software:methods:{id}:*`
🔄 `PUT /api/v1/software/{id}/methods/{method_id}` - Update method
   - Invalidates: `software:methods:{id}:*`
🔄 `DELETE /api/v1/software/{id}/methods/{method_id}` - Delete method
   - Invalidates: `software:methods:{id}:*`

## Cache API

### Cache Class Methods

```python
from app.cache import Cache

# Get from cache
value = Cache.get("my:key")

# Set in cache
Cache.set("my:key", value, ttl=300)

# Delete single key
Cache.delete("my:key")

# Delete by pattern
Cache.delete_pattern("my:key:*")

# Check existence
exists = Cache.exists("my:key")

# Get TTL
ttl = Cache.get_ttl("my:key")

# Clear all cache (use with caution!)
Cache.clear_all()
```

### Cache Decorators (Available but not used yet)

```python
from app.cache import cache_response, invalidate_cache

# Cache function response
@cache_response("my:function", ttl=600)
async def my_expensive_function(param: str):
    # ... expensive operation
    return result

# Invalidate cache after function
@invalidate_cache("my:pattern:*")
async def my_update_function(data):
    # ... update operation
    return result
```

## Performance Impact

### Expected Improvements

| Metric | Before Caching | After Caching | Improvement |
|--------|----------------|---------------|-------------|
| Software List (cold) | ~100ms | ~100ms | 0% |
| Software List (warm) | ~100ms | ~5ms | 95% |
| Search Query (cold) | ~150ms | ~150ms | 0% |
| Search Query (warm) | ~150ms | ~5ms | 97% |
| Categories | ~50ms | ~2ms | 96% |
| Software Details | ~80ms | ~3ms | 96% |

### Cache Hit Rate

Expected cache hit rates after warmup:
- Software catalog: 85-90%
- Search queries: 60-70%
- Categories/Tags: 95%+
- Software details: 80-85%

## Configuration

### Environment Variables

```env
# Redis connection URL
REDIS_URL=redis://localhost:6379/0

# Default cache TTL in seconds (5 minutes)
CACHE_TTL=300
```

### Docker Compose

```yaml
redis:
  image: redis:7-alpine
  ports:
    - "6379:6379"
  volumes:
    - redis_data:/data
  command: redis-server --appendonly yes
```

## Monitoring

### Health Check

The `/health` endpoint now includes Redis status:

```json
{
  "status": "healthy",
  "services": {
    "redis": "healthy",
    "database": "healthy"
  }
}
```

Status levels:
- `healthy` - All services operational
- `degraded` - Redis down (API still works, slower)
- `unhealthy` - Database down (API non-functional)

### Redis CLI

Connect to Redis for debugging:

```bash
# Via Docker
docker exec -it cloudpc-redis redis-cli

# Common commands
PING                    # Test connection
INFO                    # Server info
KEYS software:*         # List keys (don't use in production!)
GET "software:categories"  # Get value
TTL "software:categories"  # Check TTL
FLUSHDB                 # Clear database (careful!)
```

### Monitoring Commands

```bash
# Check cache statistics
redis-cli INFO stats

# Monitor commands in real-time
redis-cli MONITOR

# Check memory usage
redis-cli INFO memory
```

## Cache Warming (Optional)

You can warm the cache on startup to improve initial performance:

```python
# In app/main.py or a startup script
@app.on_event("startup")
async def warm_cache():
    """Warm frequently accessed cache on startup."""
    from app.api.v1.software import list_categories, list_tags
    from app.database import SessionLocal

    db = SessionLocal()
    try:
        # Warm categories
        await list_categories(db=db)
        # Warm tags
        await list_tags(db=db)
        # Warm first page of software
        # await list_curated_software(page=1, per_page=20, db=db)
    finally:
        db.close()
```

## Best Practices

### ✅ DO

- Cache expensive database queries
- Use appropriate TTLs based on data volatility
- Invalidate cache immediately after updates
- Monitor cache hit rates
- Use patterns for bulk invalidation

### ❌ DON'T

- Cache user-specific data without user ID in key
- Cache sensitive information
- Use very long TTLs for frequently changing data
- Forget to invalidate cache after updates
- Cache everything (only cache expensive operations)

## Troubleshooting

### Cache Not Working

1. Check Redis connection:
   ```bash
   curl http://localhost:8000/health
   ```

2. Verify Redis is running:
   ```bash
   docker ps | grep redis
   ```

3. Check Redis logs:
   ```bash
   docker logs cloudpc-redis
   ```

### Stale Data

If you're seeing stale data, you can:

1. Clear specific pattern:
   ```python
   from app.cache import Cache
   Cache.delete_pattern("software:*")
   ```

2. Clear all cache:
   ```bash
   docker exec cloudpc-redis redis-cli FLUSHDB
   ```

### High Memory Usage

Monitor Redis memory:
```bash
docker exec cloudpc-redis redis-cli INFO memory
```

Adjust maxmemory policy if needed:
```yaml
# docker-compose.yml
command: redis-server --appendonly yes --maxmemory 256mb --maxmemory-policy allkeys-lru
```

## Future Enhancements

### Planned Improvements

1. **Cache Middleware** (mentioned by user)
   - Automatic caching based on route decorators
   - Centralized cache logic
   - Cleaner endpoint code

2. **Cache Warming Strategy**
   - Automatic cache warming on startup
   - Background refresh before expiration
   - Predictive cache warming based on usage patterns

3. **Advanced Features**
   - Cache versioning for breaking changes
   - Distributed caching for multiple instances
   - Cache compression for large objects
   - Redis Cluster support for scalability

4. **Metrics & Analytics**
   - Prometheus metrics for cache hits/misses
   - Grafana dashboards for cache performance
   - Alert on cache failure or low hit rates

## Testing Cache

### Manual Testing

```python
# Test cache set/get
from app.cache import Cache

# Set a value
Cache.set("test:key", {"data": "value"}, ttl=60)

# Get the value
value = Cache.get("test:key")
print(value)  # {'data': 'value'}

# Check TTL
ttl = Cache.get_ttl("test:key")
print(f"Expires in {ttl} seconds")

# Delete
Cache.delete("test:key")
```

### Performance Testing

```bash
# Install dependencies
pip install locust

# Create locustfile.py
# Run load test
locust -f locustfile.py --host=http://localhost:8000
```

## Summary

Redis caching has been successfully integrated with:
- ✅ Redis server in Docker Compose
- ✅ Cache client with automatic serialization
- ✅ 6 cached endpoint types
- ✅ Intelligent cache invalidation
- ✅ Health monitoring
- ✅ Configurable TTLs
- ✅ Pattern-based bulk operations

Expected performance improvement: **80-95% reduction in response time** for cached endpoints.
