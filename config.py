import json, os, colorama

colorama.init()

def generate_default_config():
    cfg = {}
    cfg['HOST'] = '0.0.0.0'
    cfg['PORT'] = 6060
    return cfg

if not os.path.isfile(os.path.abspath(os.path.join(os.path.dirname(__file__), 'config.json'))):
    with open(os.path.abspath(os.path.join(os.path.dirname(__file__), 'config.json')), 'w') as fp:
        fp.write(json.dumps(generate_default_config()))
        fp.close()

class Cfg:
    @property
    def raw(self) -> bytes:
        data = b''
        with open(os.path.abspath(os.path.join(os.path.dirname(__file__), 'config.json')), 'rb') as fp:
            for xb in fp.read():
                data += xb.to_bytes()
            fp.close()
        return data
    
    @property
    def raw_str(self) -> str:
        return self.raw.decode('utf-8')
    
    def __str__(self) -> str:
        return self.raw.decode('utf-8')
    
    @property
    def raw_dict(self) -> dict:
        try:
            return json.loads(self.raw_str)
        except:
            return {}
        
    @property
    def config(self):
        return self.__store__(self)
        
    class __store__:
        def __init__(self, _m):
            self._d = _m.raw_dict
        
        @property
        def server_host(self) -> str:
            v = self._d.get('HOST')
            if not isinstance(v, str) and not v == None:
                print(f"{colorama.Back.RED} cfg.err {colorama.Back.RESET}{colorama.Fore.RED}⫸{colorama.Fore.RESET} HOST value is unident. (incorrect type)")
                return 0
            return self._d.get('HOST', '0.0.0.0')
        
        @property
        def server_port(self) -> int:
            v = self._d.get('PORT')
            if not isinstance(v, int) and not v == None:
                print(f"{colorama.Back.RED} cfg.err {colorama.Back.RESET}{colorama.Fore.RED}⫸{colorama.Fore.RESET} PORT value is unident. (incorrect type)")
                return 0
            return self._d.get('PORT', 6060)
        
        @property
        def api_key(self) -> str:
            v = self._d.get('API_KEY')
            if not isinstance(v, str) and not v == None:
                print(f"{colorama.Back.RED} cfg.err {colorama.Back.RESET}{colorama.Fore.RED}⫸{colorama.Fore.RESET} API_KEY value is unident. (incorrect type)")
                return ''
            return self._d.get('API_KEY', '')