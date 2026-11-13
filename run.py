from app import create_app

app = create_app()

if __name__ == '__main__':
    # Local prototype only. Do not expose directly to the public internet.
    app.run(host='127.0.0.1', port=5000, debug=False)
