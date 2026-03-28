# mock-api
Mock REST API server for testing. Zero dependencies.
## Usage
```bash
python3 mock_api.py 3000
python3 mock_api.py 8080 seed.json
# Then: curl localhost:3000/users -X POST -d '{"name":"Alice"}'
```
