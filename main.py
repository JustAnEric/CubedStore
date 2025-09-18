from quart import Quart
from quart_cors import cors

import os, json, importlib

class MainApp(Quart):
    def __init__(self):
        super().__init__(
            __name__
        )
        
        self.cfg = Cfg()
        self.db = ("main.db", DB(self))
        
        self.cors = cors(self, send_origin_wildcard=True)
        
        @self.errorhandler(400)
        @self.errorhandler(401)
        @self.errorhandler(403)
        @self.errorhandler(404)
        @self.errorhandler(405)
        @self.errorhandler(500)
        async def quart_error(error):
            return { "exitcode": error.code, "message": error.description }
        
        for xff in os.listdir(os.path.abspath(os.path.join(os.path.dirname(__file__), 'extensions'))):
            if os.path.isdir(os.path.abspath(os.path.join(os.path.dirname(__file__), 'extensions', xff))):
                if (os.path.isfile(os.path.abspath(os.path.join(os.path.dirname(__file__), 'extensions', xff, 'blueprint.py'))) 
                and os.path.isfile(os.path.abspath(os.path.join(os.path.dirname(__file__), 'extensions', xff, 'bp_config.json')))):
                    mod = importlib.import_module(f'extensions.{xff}.blueprint', '.')
                    self.register_blueprint(mod.Main(self, xff, __name__))
                    print(f"✅ Registered blueprint \"{xff}\" to main module Quart app successfully")
        
        
    def run(self):
        return super().run(
            host = self.cfg.config.server_host,
            port = self.cfg.config.server_port,
            use_reloader = False,
            debug = False
        )

if __name__ == "__main__":
    from config import Cfg
    from db import DB
    
    app = MainApp()
    app.run()