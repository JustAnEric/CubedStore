from quart import Blueprint, request, render_template
from main import MainApp

class Main(Blueprint):
    def __init__(self, root: MainApp, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.root : MainApp = root
        
        @self.get('/')
        async def main_index():
            return await render_template('index.html')