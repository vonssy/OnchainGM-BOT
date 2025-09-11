from web3 import Web3
from web3.exceptions import TransactionNotFound
from eth_account import Account
from aiohttp import ClientResponseError, ClientSession, ClientTimeout, BasicAuth
from aiohttp_socks import ProxyConnector
from fake_useragent import FakeUserAgent
from datetime import datetime
from dotenv import load_dotenv
from colorama import *
import asyncio, random, time, json, re, os, pytz

load_dotenv()

IS_GIWA = str(os.getenv("GIWA_NETWORK", "FALSE")).strip().lower() == "true"
IS_GOKITE = str(os.getenv("GOKITE_NETWORK", "FALSE")).strip().lower() == "true"
IS_INTUITION = str(os.getenv("INTUITION_NETWORK", "FALSE")).strip().lower() == "true"
IS_PHAROS = str(os.getenv("PHAROS_NETWORK", "FALSE")).strip().lower() == "true"
IS_RISE   = str(os.getenv("RISE_NETWORK", "FALSE")).strip().lower() == "true"
IS_XOS    = str(os.getenv("XOS_NETWORK", "FALSE")).strip().lower() == "true"

wib = pytz.timezone('Asia/Jakarta')
class GM:
    def __init__(self) -> None:
        self.BASE_API = "https://zevzyzupcazraidfuegn.supabase.co/rest/v1"
        self.GIWA_NETWORK = {
            "network_name": "Giwa Sepolia",
            "ticker": "ETH",
            "rpc_url": "https://sepolia-rpc.giwa.io/",
            "explorer": "https://sepolia-explorer.giwa.io/tx/",
            "network_id": 91342,
            "onchain_gm": {
                "contract": "0x59c27c39A126a9B5eCADdd460C230C857e1Deb35"
            },
            "deploy": {
                "contract": "0xa3d9Fbd0edB10327ECB73D2C72622E505dF468a2",
                "amount": 0.000035,
            },
            "gas_fee": 0.001
        }
        self.GOKITE_NETWORK = {
            "network_name": "Gokite",
            "ticker": "KITE",
            "rpc_url": "https://rpc-testnet.gokite.ai/",
            "explorer": "https://testnet.kitescan.ai/tx/",
            "network_id": 2368,
            "onchain_gm": {
                "contract": "0xC21dF1Bb620ebe7f5aE0144df50DE28ce0D47ae7"
            },
            "deploy": {
                "contract": "0x59c27c39A126a9B5eCADdd460C230C857e1Deb35",
                "amount": 0.0005,
            },
            "gas_fee": 0.001
        }
        self.INTUITION_NETWORK = {
            "network_name": "Intuition",
            "ticker": "tTRUST",
            "rpc_url": "https://testnet.rpc.intuition.systems/http",
            "explorer": "https://testnet.explorer.intuition.systems/tx/",
            "network_id": 13579,
            "onchain_gm": {
                "contract": "0x59c27c39A126a9B5eCADdd460C230C857e1Deb35"
            },
            "deploy": {
                "contract": "0x235e23954ACde3b6308A087Ee0C44a1a85F5D041",
                "amount": 0.002,
            },
            "gas_fee": 0.1
        }
        self.PHAROS_NETWORK = {
            "network_name": "Pharos",
            "ticker": "PHRS",
            "rpc_url": "https://testnet.dplabs-internal.com/",
            "explorer": "https://testnet.pharosscan.xyz/tx/",
            "network_id": 688688,
            "onchain_gm": {
                "contract": "0xa89E3e260C85d19c0b940245FDdb1e845C93dED8"
            },
            "deploy": {
                "contract": "0x178f55FaA0845Ae2e6348d53B9Ff3E869916b939",
                "amount": 0.000035,
            },
            "gas_fee": 1
        }
        self.RISE_NETWORK = {
            "network_name": "RISE",
            "ticker": "ETH",
            "rpc_url": "https://testnet.riselabs.xyz/",
            "explorer": "https://explorer.testnet.riselabs.xyz/tx/",
            "network_id": 11155931,
            "onchain_gm": {
                "contract": "0xC9F0ea5DD7D83Fb1A7fcD96F21FB0BdCe59d25D6"
            },
            "deploy": {
                "contract": "0xA8f5448Ed409CD255543c733610e0FB5FbABa0fb",
                "amount": 0.000035,
            },
            "gas_fee": 0.0001
        }
        self.XOS_NETWORK = {
            "network_name": "XOS",
            "ticker": "XOS",
            "rpc_url": "https://testnet-rpc.xoscan.io/",
            "explorer": "https://testnet.xoscan.io/tx/",
            "network_id": 1267,
            "onchain_gm": {
                "contract": "0x178f55FaA0845Ae2e6348d53B9Ff3E869916b939"
            },
            "deploy": {
                "contract": "0x59c27c39A126a9B5eCADdd460C230C857e1Deb35",
                "amount": 0.02,
            },
            "gas_fee": 11.25
        }
        self.CONTRACT_ABI = [
            {
                "type": "function",
                "name": "timeUntilNextGM",
                "stateMutability": "view",
                "inputs": [
                    { "internalType": "address", "name": "user", "type": "address" }
                ],
                "outputs": [
                    { "internalType": "uint256", "name": "", "type": "uint256" }
                ]
            },
            {
                "type": "function",
                "name": "GM_FEE",
                "stateMutability": "view",
                "inputs": [],
                "outputs": [
                    { "internalType": "uint256", "name": "", "type": "uint256" }
                ]
            },
            {
                "type": "function",
                "name": "onChainGM",
                "stateMutability": "payable",
                "inputs": [
                    { "internalType": "address", "name": "referrer", "type": "address" }
                ],
                "outputs": []
            },
            {
                "type": "function",
                "name": "deploy",
                "stateMutability": "payable",
                "inputs": [],
                "outputs": []
            },
        ]
        self.HEADERS = {}
        self.proxies = []
        self.proxy_index = 0
        self.account_proxies = {}
        self.deploy_count = 0

    def clear_terminal(self):
        os.system('cls' if os.name == 'nt' else 'clear')

    def log(self, message):
        print(
            f"{Fore.CYAN + Style.BRIGHT}[ {datetime.now().astimezone(wib).strftime('%x %X %Z')} ]{Style.RESET_ALL}"
            f"{Fore.WHITE + Style.BRIGHT} | {Style.RESET_ALL}{message}",
            flush=True
        )

    def welcome(self):
        print(
            f"""
        {Fore.GREEN + Style.BRIGHT}Onchain GM {Fore.BLUE + Style.BRIGHT}Auto BOT
            """
            f"""
        {Fore.GREEN + Style.BRIGHT}Rey? {Fore.YELLOW + Style.BRIGHT}<INI WATERMARK>
            """
        )

    def format_seconds(self, seconds):
        hours, remainder = divmod(seconds, 3600)
        minutes, seconds = divmod(remainder, 60)
        return f"{int(hours):02}:{int(minutes):02}:{int(seconds):02}"
    
    async def load_proxies(self):
        filename = "proxy.txt"
        try:
            if not os.path.exists(filename):
                self.log(f"{Fore.RED + Style.BRIGHT}File {filename} Not Found.{Style.RESET_ALL}")
                return
            with open(filename, 'r') as f:
                self.proxies = [line.strip() for line in f.read().splitlines() if line.strip()]
            
            if not self.proxies:
                self.log(f"{Fore.RED + Style.BRIGHT}No Proxies Found.{Style.RESET_ALL}")
                return

            self.log(
                f"{Fore.GREEN + Style.BRIGHT}Proxies Total  : {Style.RESET_ALL}"
                f"{Fore.WHITE + Style.BRIGHT}{len(self.proxies)}{Style.RESET_ALL}"
            )
        
        except Exception as e:
            self.log(f"{Fore.RED + Style.BRIGHT}Failed To Load Proxies: {e}{Style.RESET_ALL}")
            self.proxies = []

    def check_proxy_schemes(self, proxies):
        schemes = ["http://", "https://", "socks4://", "socks5://"]
        if any(proxies.startswith(scheme) for scheme in schemes):
            return proxies
        return f"http://{proxies}"

    def get_next_proxy_for_account(self, account):
        if account not in self.account_proxies:
            if not self.proxies:
                return None
            proxy = self.check_proxy_schemes(self.proxies[self.proxy_index])
            self.account_proxies[account] = proxy
            self.proxy_index = (self.proxy_index + 1) % len(self.proxies)
        return self.account_proxies[account]

    def rotate_proxy_for_account(self, account):
        if not self.proxies:
            return None
        proxy = self.check_proxy_schemes(self.proxies[self.proxy_index])
        self.account_proxies[account] = proxy
        self.proxy_index = (self.proxy_index + 1) % len(self.proxies)
        return proxy
    
    def build_proxy_config(self, proxy=None):
        if not proxy:
            return None, None, None

        if proxy.startswith("socks"):
            connector = ProxyConnector.from_url(proxy)
            return connector, None, None

        elif proxy.startswith("http"):
            match = re.match(r"http://(.*?):(.*?)@(.*)", proxy)
            if match:
                username, password, host_port = match.groups()
                clean_url = f"http://{host_port}"
                auth = BasicAuth(username, password)
                return None, clean_url, auth
            else:
                return None, proxy, None

        raise Exception("Unsupported Proxy Type.")
    
    def generate_address(self, account: str):
        try:
            account = Account.from_key(account)
            address = account.address
            
            return address
        except Exception as e:
            self.log(
                f"{Fore.CYAN+Style.BRIGHT}Status  :{Style.RESET_ALL}"
                f"{Fore.RED+Style.BRIGHT} Generate Address Failed {Style.RESET_ALL}"
                f"{Fore.MAGENTA+Style.BRIGHT}-{Style.RESET_ALL}"
                f"{Fore.YELLOW+Style.BRIGHT} {str(e)} {Style.RESET_ALL}                  "
            )
            return None
        
    def mask_account(self, account):
        try:
            mask_account = account[:6] + '*' * 6 + account[-6:]
            return mask_account
        except Exception as e:
            return None
        
    def generate_transaction_payload(self, address: str, network: dict, tx_hash: str):
        return {
            "user_address": address, 
            "network_id": network["network_id"], 
            "network_name": network["network_name"], 
            "transaction_hash": tx_hash
        }
        
    async def get_web3_with_check(self, address: str, network: dict, use_proxy: bool, retries=3, timeout=60):
        request_kwargs = {"timeout": timeout}

        proxy = self.get_next_proxy_for_account(address) if use_proxy else None

        if use_proxy and proxy:
            request_kwargs["proxies"] = {"http": proxy, "https": proxy}

        for attempt in range(retries):
            try:
                web3 = Web3(Web3.HTTPProvider(network["rpc_url"], request_kwargs=request_kwargs))
                web3.eth.get_block_number()
                return web3
            except Exception as e:
                if attempt < retries - 1:
                    await asyncio.sleep(3)
                    continue
                raise Exception(f"Failed to Connect to RPC: {str(e)}")
            
    async def get_token_balance(self, address: str, network: dict, use_proxy: bool):
        try:
            web3 = await self.get_web3_with_check(address, network, use_proxy)
            balance = web3.eth.get_balance(address)
            token_balance = web3.from_wei(balance, "ether")

            return token_balance
        except Exception as e:
            self.log(
                f"{Fore.CYAN+Style.BRIGHT}   Message  :{Style.RESET_ALL}"
                f"{Fore.RED+Style.BRIGHT} {str(e)} {Style.RESET_ALL}"
            )
            return None
        
    async def send_raw_transaction_with_retries(self, account, web3, tx, retries=5):
        for attempt in range(retries):
            try:
                signed_tx = web3.eth.account.sign_transaction(tx, account)
                raw_tx = web3.eth.send_raw_transaction(signed_tx.raw_transaction)
                tx_hash = web3.to_hex(raw_tx)
                return tx_hash
            except TransactionNotFound:
                pass
            except Exception as e:
                self.log(
                    f"{Fore.CYAN + Style.BRIGHT}   Message  :{Style.RESET_ALL}"
                    f"{Fore.YELLOW + Style.BRIGHT} [Attempt {attempt + 1}] Send TX Error: {str(e)} {Style.RESET_ALL}"
                )
            await asyncio.sleep(2 ** attempt)
        raise Exception("Transaction Hash Not Found After Maximum Retries")

    async def wait_for_receipt_with_retries(self, web3, tx_hash, retries=5):
        for attempt in range(retries):
            try:
                receipt = await asyncio.to_thread(web3.eth.wait_for_transaction_receipt, tx_hash, timeout=300)
                return receipt
            except TransactionNotFound:
                pass
            except Exception as e:
                self.log(
                    f"{Fore.CYAN + Style.BRIGHT}   Message  :{Style.RESET_ALL}"
                    f"{Fore.YELLOW + Style.BRIGHT} [Attempt {attempt + 1}] Wait for Receipt Error: {str(e)} {Style.RESET_ALL}"
                )
            await asyncio.sleep(2 ** attempt)
        raise Exception("Transaction Receipt Not Found After Maximum Retries")
    
    async def time_until_next_gm(self, address: str, network: dict, use_proxy: bool):
        try:
            web3 = await self.get_web3_with_check(address, network, use_proxy)

            contract_address = web3.to_checksum_address(network["onchain_gm"]["contract"])
            token_contract = web3.eth.contract(address=contract_address, abi=self.CONTRACT_ABI)
            next_gm_time = token_contract.functions.timeUntilNextGM(address).call()

            return next_gm_time
        except Exception as e:
            self.log(
                f"{Fore.CYAN+Style.BRIGHT}   Message  :{Style.RESET_ALL}"
                f"{Fore.RED+Style.BRIGHT} {str(e)} {Style.RESET_ALL}"
            )
            return None
        
    async def gm_fee(self, address: str, network: dict, use_proxy: bool):
        try:
            web3 = await self.get_web3_with_check(address, network, use_proxy)

            contract_address = web3.to_checksum_address(network["onchain_gm"]["contract"])
            token_contract = web3.eth.contract(address=contract_address, abi=self.CONTRACT_ABI)
            gm_fee = token_contract.functions.GM_FEE().call()
            
            return gm_fee
        except Exception as e:
            self.log(
                f"{Fore.CYAN+Style.BRIGHT}   Message  :{Style.RESET_ALL}"
                f"{Fore.RED+Style.BRIGHT} {str(e)} {Style.RESET_ALL}"
            )
            return None
        
    async def perform_gm(self, account: str, address: str, network: dict, gm_fee: int, use_proxy: bool):
        try:
            web3 = await self.get_web3_with_check(address, network, use_proxy)

            token_address = web3.to_checksum_address(network["onchain_gm"]["contract"])
            token_contract = web3.eth.contract(address=token_address, abi=self.CONTRACT_ABI)

            gm_data = token_contract.functions.onChainGM(address)
            estimated_gas = gm_data.estimate_gas({"from": address, "value": gm_fee})

            max_priority_fee = web3.to_wei(network["gas_fee"], "gwei")
            max_fee = max_priority_fee

            gm_tx = gm_data.build_transaction({
                "from": address,
                "value": gm_fee,
                "gas": int(estimated_gas * 1.2),
                "maxFeePerGas": int(max_fee),
                "maxPriorityFeePerGas": int(max_priority_fee),
                "nonce": web3.eth.get_transaction_count(address, "pending"),
                "chainId": web3.eth.chain_id,
            })

            tx_hash = await self.send_raw_transaction_with_retries(account, web3, gm_tx)
            receipt = await self.wait_for_receipt_with_retries(web3, tx_hash)
            block_number = receipt.blockNumber

            return tx_hash, block_number
        except Exception as e:
            self.log(
                f"{Fore.CYAN+Style.BRIGHT}   Message  :{Style.RESET_ALL}"
                f"{Fore.RED+Style.BRIGHT} {str(e)} {Style.RESET_ALL}"
            )
            return None, None
        
    async def perform_deploy(self, account: str, address: str, network: dict, use_proxy: bool):
        try:
            web3 = await self.get_web3_with_check(address, network, use_proxy)

            amount_to_wei = web3.to_wei(network["deploy"]["amount"], "ether")

            token_address = web3.to_checksum_address(network["deploy"]["contract"])
            token_contract = web3.eth.contract(address=token_address, abi=self.CONTRACT_ABI)

            deploy_data = token_contract.functions.deploy()
            estimated_gas = deploy_data.estimate_gas({"from": address, "value": amount_to_wei})

            max_priority_fee = web3.to_wei(network["gas_fee"], "gwei")
            max_fee = max_priority_fee

            deploy_tx = deploy_data.build_transaction({
                "from": address,
                "value": amount_to_wei,
                "gas": int(estimated_gas * 1.2),
                "maxFeePerGas": int(max_fee),
                "maxPriorityFeePerGas": int(max_priority_fee),
                "nonce": web3.eth.get_transaction_count(address, "pending"),
                "chainId": web3.eth.chain_id,
            })

            tx_hash = await self.send_raw_transaction_with_retries(account, web3, deploy_tx)
            receipt = await self.wait_for_receipt_with_retries(web3, tx_hash)
            block_number = receipt.blockNumber

            return tx_hash, block_number
        except Exception as e:
            self.log(
                f"{Fore.CYAN+Style.BRIGHT}   Message  :{Style.RESET_ALL}"
                f"{Fore.RED+Style.BRIGHT} {str(e)} {Style.RESET_ALL}"
            )
            return None, None
        
    async def print_timer(self):
        for remaining in range(random.randint(5, 10), 0, -1):
            print(
                f"{Fore.CYAN + Style.BRIGHT}[ {datetime.now().astimezone(wib).strftime('%x %X %Z')} ]{Style.RESET_ALL}"
                f"{Fore.WHITE + Style.BRIGHT} | {Style.RESET_ALL}"
                f"{Fore.BLUE + Style.BRIGHT}Wait For{Style.RESET_ALL}"
                f"{Fore.WHITE + Style.BRIGHT} {remaining} {Style.RESET_ALL}"
                f"{Fore.BLUE + Style.BRIGHT}Seconds For Next Tx...{Style.RESET_ALL}",
                end="\r",
                flush=True
            )
            await asyncio.sleep(1)
    
    def print_deploy_question(self):
        while True:
            try:
                deploy_count = int(input(f"{Fore.YELLOW + Style.BRIGHT}Enter Deploy Count -> {Style.RESET_ALL}").strip())
                if deploy_count > 0:
                    self.deploy_count = deploy_count
                    break
                else:
                    print(f"{Fore.RED + Style.BRIGHT}Please enter positive number.{Style.RESET_ALL}")
            except ValueError:
                print(f"{Fore.RED + Style.BRIGHT}Invalid input. Enter a number.{Style.RESET_ALL}")

    def print_question(self):
        while True:
            try:
                print(f"{Fore.GREEN + Style.BRIGHT}Select Option:{Style.RESET_ALL}")
                print(f"{Fore.WHITE + Style.BRIGHT}1. Onchain GM{Style.RESET_ALL}")
                print(f"{Fore.WHITE + Style.BRIGHT}2. Deploy Contract{Style.RESET_ALL}")
                print(f"{Fore.WHITE + Style.BRIGHT}3. Run All Features{Style.RESET_ALL}")
                option = int(input(f"{Fore.BLUE + Style.BRIGHT}Choose [1/2/3] -> {Style.RESET_ALL}").strip())

                if option in [1, 2, 3]:
                    option_type = (
                        "Onchain GM" if option == 1 else 
                        "Deploy Contract" if option == 2 else 
                        "Run All Features"
                    )
                    print(f"{Fore.GREEN + Style.BRIGHT}{option_type} Selected.{Style.RESET_ALL}")
                    if option in [2, 3]:
                        self.print_deploy_question()
                    break
                else:
                    print(f"{Fore.RED + Style.BRIGHT}Please enter either 1, 2, or 3.{Style.RESET_ALL}")
            except ValueError:
                print(f"{Fore.RED + Style.BRIGHT}Invalid input. Enter a number (1, 2, or 3).{Style.RESET_ALL}")

        while True:
            try:
                print(f"{Fore.WHITE + Style.BRIGHT}1. Run With Proxy{Style.RESET_ALL}")
                print(f"{Fore.WHITE + Style.BRIGHT}2. Run Without Proxy{Style.RESET_ALL}")
                proxy_choice = int(input(f"{Fore.BLUE + Style.BRIGHT}Choose [1/2] -> {Style.RESET_ALL}").strip())

                if proxy_choice in [1, 2]:
                    proxy_type = (
                        "With" if proxy_choice == 1 else 
                        "Without"
                    )
                    print(f"{Fore.GREEN + Style.BRIGHT}Run {proxy_type} Proxy Selected.{Style.RESET_ALL}")
                    break
                else:
                    print(f"{Fore.RED + Style.BRIGHT}Please enter either 1 or 2.{Style.RESET_ALL}")
            except ValueError:
                print(f"{Fore.RED + Style.BRIGHT}Invalid input. Enter a number (1 or 2).{Style.RESET_ALL}")

        rotate_proxy = False
        if proxy_choice == 1:
            while True:
                rotate_proxy = input(f"{Fore.BLUE + Style.BRIGHT}Rotate Invalid Proxy? [y/n] -> {Style.RESET_ALL}").strip()

                if rotate_proxy in ["y", "n"]:
                    rotate_proxy = rotate_proxy == "y"
                    break
                else:
                    print(f"{Fore.RED + Style.BRIGHT}Invalid input. Enter 'y' or 'n'.{Style.RESET_ALL}")

        return option, proxy_choice, rotate_proxy
    
    async def check_connection(self, proxy_url=None):
        connector, proxy, proxy_auth = self.build_proxy_config(proxy_url)
        try:
            async with ClientSession(connector=connector, timeout=ClientTimeout(total=30)) as session:
                async with session.get(url="https://api.ipify.org?format=json", proxy=proxy, proxy_auth=proxy_auth) as response:
                    response.raise_for_status()
                    return True
        except (Exception, ClientResponseError) as e:
            self.log(
                f"{Fore.CYAN+Style.BRIGHT}Status  :{Style.RESET_ALL}"
                f"{Fore.RED+Style.BRIGHT} Connection Not 200 OK {Style.RESET_ALL}"
                f"{Fore.MAGENTA+Style.BRIGHT}-{Style.RESET_ALL}"
                f"{Fore.YELLOW+Style.BRIGHT} {str(e)} {Style.RESET_ALL}"
            )
            return None
        
    async def gm_transactions(self, address: str, network: dict, tx_hash: str, use_proxy: bool, retries=5):
        url = f"{self.BASE_API}/gm_transactions"
        data = json.dumps(self.generate_transaction_payload(address, network, tx_hash))
        headers = {
            **self.HEADERS[address],
            "Content-Length": str(len(data)),
            "Content-Type": "application/json"
        }
        await asyncio.sleep(3)
        for attempt in range(retries):
            proxy_url = self.get_next_proxy_for_account(address) if use_proxy else None
            connector, proxy, proxy_auth = self.build_proxy_config(proxy_url)
            try:
                async with ClientSession(connector=connector, timeout=ClientTimeout(total=120)) as session:
                    async with session.post(url=url, headers=headers, data=data, proxy=proxy, proxy_auth=proxy_auth) as response:
                        response.raise_for_status()
                        return True
            except (Exception, ClientResponseError) as e:
                if attempt < retries:
                    await asyncio.sleep(5)
                    continue
                self.log(
                    f"{Fore.CYAN+Style.BRIGHT}   Submit   :{Style.RESET_ALL}"
                    f"{Fore.RED+Style.BRIGHT} Failed {Style.RESET_ALL}"
                    f"{Fore.MAGENTA+Style.BRIGHT}-{Style.RESET_ALL}"
                    f"{Fore.YELLOW+Style.BRIGHT} {str(e)} {Style.RESET_ALL}"
                )
                return None
        
    async def deploy_transactions(self, address: str, network: dict, tx_hash: str, use_proxy: bool, retries=5):
        url = f"{self.BASE_API}/deploy_transactions"
        data = json.dumps(self.generate_transaction_payload(address, network, tx_hash))
        headers = {
            **self.HEADERS[address],
            "Content-Length": str(len(data)),
            "Content-Type": "application/json"
        }
        await asyncio.sleep(3)
        for attempt in range(retries):
            proxy_url = self.get_next_proxy_for_account(address) if use_proxy else None
            connector, proxy, proxy_auth = self.build_proxy_config(proxy_url)
            try:
                async with ClientSession(connector=connector, timeout=ClientTimeout(total=120)) as session:
                    async with session.post(url=url, headers=headers, data=data, proxy=proxy, proxy_auth=proxy_auth) as response:
                        response.raise_for_status()
                        return True
            except (Exception, ClientResponseError) as e:
                if attempt < retries:
                    await asyncio.sleep(5)
                    continue
                self.log(
                    f"{Fore.CYAN+Style.BRIGHT}   Submit   :{Style.RESET_ALL}"
                    f"{Fore.RED+Style.BRIGHT} Failed {Style.RESET_ALL}"
                    f"{Fore.MAGENTA+Style.BRIGHT}-{Style.RESET_ALL}"
                    f"{Fore.YELLOW+Style.BRIGHT} {str(e)} {Style.RESET_ALL}"
                )
                return None
        
    async def process_check_connection(self, address: str, use_proxy: bool, rotate_proxy: bool):
        while True:
            proxy = self.get_next_proxy_for_account(address) if use_proxy else None
            self.log(
                f"{Fore.CYAN+Style.BRIGHT}Proxy   :{Style.RESET_ALL}"
                f"{Fore.WHITE + Style.BRIGHT} {proxy} {Style.RESET_ALL}"
            )

            is_valid = await self.check_connection(proxy)
            if not is_valid:
                if rotate_proxy:
                    proxy = self.rotate_proxy_for_account(address)
                    await asyncio.sleep(1)
                    continue

                return False
            
            return True
    
    async def process_perform_gm(self, account: str, address: str, network: dict, gm_fee: int, use_proxy: bool):
        next_gm_time_secs = await self.time_until_next_gm(address, network, use_proxy)
        if next_gm_time_secs is None: return False

        now_time = int(time.time())
        next_gm = int(time.time()) + next_gm_time_secs

        if now_time < next_gm:
            formatted_next_gm = datetime.fromtimestamp(next_gm).astimezone(wib).strftime("%x %X %Z")
            self.log(
                f"{Fore.CYAN+Style.BRIGHT}   Status   :{Style.RESET_ALL}"
                f"{Fore.YELLOW+Style.BRIGHT} Already Performed {Style.RESET_ALL}"
                f"{Fore.MAGENTA+Style.BRIGHT}-{Style.RESET_ALL}"
                f"{Fore.CYAN+Style.BRIGHT} Next GM at {Style.RESET_ALL}"
                f"{Fore.WHITE+Style.BRIGHT}{formatted_next_gm}{Style.RESET_ALL}"
            )
            return False
        
        tx_hash, block_number = await self.perform_gm(account, address, network, gm_fee, use_proxy)
        if tx_hash and block_number:
            self.log(
                f"{Fore.CYAN+Style.BRIGHT}   Status   :{Style.RESET_ALL}"
                f"{Fore.GREEN+Style.BRIGHT} Success {Style.RESET_ALL}                                   "
            )
            self.log(
                f"{Fore.CYAN+Style.BRIGHT}   Block    :{Style.RESET_ALL}"
                f"{Fore.WHITE+Style.BRIGHT} {block_number} {Style.RESET_ALL}"
            )
            self.log(
                f"{Fore.CYAN+Style.BRIGHT}   Tx Hash  :{Style.RESET_ALL}"
                f"{Fore.WHITE+Style.BRIGHT} {tx_hash} {Style.RESET_ALL}"
            )
            self.log(
                f"{Fore.CYAN+Style.BRIGHT}   Explorer :{Style.RESET_ALL}"
                f"{Fore.WHITE+Style.BRIGHT} {network['explorer']}{tx_hash} {Style.RESET_ALL}"
            )
            return tx_hash
        
        else:
            self.log(
                f"{Fore.CYAN+Style.BRIGHT}   Status   :{Style.RESET_ALL}"
                f"{Fore.RED+Style.BRIGHT} Perform On-Chain Failed {Style.RESET_ALL}"
            )
            return False
    
    async def process_perform_deploy(self, account: str, address: str, network: dict, use_proxy: bool):
        tx_hash, block_number = await self.perform_deploy(account, address, network, use_proxy)
        if tx_hash and block_number:
            self.log(
                f"{Fore.CYAN+Style.BRIGHT}   Status   :{Style.RESET_ALL}"
                f"{Fore.GREEN+Style.BRIGHT} Success {Style.RESET_ALL}                                   "
            )
            self.log(
                f"{Fore.CYAN+Style.BRIGHT}   Block    :{Style.RESET_ALL}"
                f"{Fore.WHITE+Style.BRIGHT} {block_number} {Style.RESET_ALL}"
            )
            self.log(
                f"{Fore.CYAN+Style.BRIGHT}   Tx Hash  :{Style.RESET_ALL}"
                f"{Fore.WHITE+Style.BRIGHT} {tx_hash} {Style.RESET_ALL}"
            )
            self.log(
                f"{Fore.CYAN+Style.BRIGHT}   Explorer :{Style.RESET_ALL}"
                f"{Fore.WHITE+Style.BRIGHT} {network['explorer']}{tx_hash} {Style.RESET_ALL}"
            )
            return tx_hash
        
        else:
            self.log(
                f"{Fore.CYAN+Style.BRIGHT}   Status   :{Style.RESET_ALL}"
                f"{Fore.RED+Style.BRIGHT} Perform On-Chain Failed {Style.RESET_ALL}"
            )
            return False

    async def process_option_1(self, account: str, address: str, network: dict, use_proxy: bool):
        self.log(f"{Fore.CYAN + Style.BRIGHT}Say GM  :{Style.RESET_ALL}                                   ")
        self.log(
            f"{Fore.CYAN+Style.BRIGHT}   Network  :{Style.RESET_ALL}"
            f"{Fore.BLUE+Style.BRIGHT} {network['network_name']} {Style.RESET_ALL}"
        )

        gm_fee = await self.gm_fee(address, network, use_proxy)
        if gm_fee is None: return False

        gm_fee_raw = gm_fee / (10**18)

        self.log(
            f"{Fore.CYAN+Style.BRIGHT}   Amount   :{Style.RESET_ALL}"
            f"{Fore.WHITE+Style.BRIGHT} {gm_fee_raw} {network['ticker']} {Style.RESET_ALL}"
        )

        balance = await self.get_token_balance(address, network, use_proxy)

        self.log(
            f"{Fore.CYAN+Style.BRIGHT}   Balance  :{Style.RESET_ALL}"
            f"{Fore.WHITE+Style.BRIGHT} {balance} {network['ticker']} {Style.RESET_ALL}"
        )

        if balance is None:
            self.log(
                f"{Fore.CYAN+Style.BRIGHT}   Status   :{Style.RESET_ALL}"
                f"{Fore.YELLOW+Style.BRIGHT} Fetch {network['ticker']} Token Balance Failed {Style.RESET_ALL}"
            )
            return
        
        if balance < gm_fee_raw:
            self.log(
                f"{Fore.CYAN+Style.BRIGHT}   Status   :{Style.RESET_ALL}"
                f"{Fore.YELLOW+Style.BRIGHT} Insufficient {network['ticker']} Token Balance {Style.RESET_ALL}"
            )
            return
        
        tx_hash = await self.process_perform_gm(account, address, network, gm_fee, use_proxy)
        if not tx_hash: return

        submit = await self.gm_transactions(address, network, tx_hash, use_proxy)
        if submit:
            self.log(
                f"{Fore.CYAN+Style.BRIGHT}   Submit   :{Style.RESET_ALL}"
                f"{Fore.GREEN+Style.BRIGHT} Success {Style.RESET_ALL}"
            )

    async def process_option_2(self, account: str, address: str, network: dict, use_proxy: bool):
        self.log(
            f"{Fore.CYAN + Style.BRIGHT}Deploy  :{Style.RESET_ALL}"
            f"{Fore.GREEN + Style.BRIGHT} {network['network_name']} {Style.RESET_ALL}                                   "
        )
        for i in range(self.deploy_count):
            self.log(
                f"{Fore.GREEN+Style.BRIGHT} ● {Style.RESET_ALL}"
                f"{Fore.WHITE+Style.BRIGHT}{i+1}{Style.RESET_ALL}"
                f"{Fore.MAGENTA+Style.BRIGHT} Of {Style.RESET_ALL}"
                f"{Fore.WHITE+Style.BRIGHT}{self.deploy_count}{Style.RESET_ALL}                                   "
            )

            self.log(
                f"{Fore.CYAN+Style.BRIGHT}   Network  :{Style.RESET_ALL}"
                f"{Fore.BLUE+Style.BRIGHT} {network['network_name']} {Style.RESET_ALL}"
            )

            self.log(
                f"{Fore.CYAN+Style.BRIGHT}   Amount   :{Style.RESET_ALL}"
                f"{Fore.WHITE+Style.BRIGHT} {network['deploy']['amount']} {network['ticker']} {Style.RESET_ALL}"
            )

            balance = await self.get_token_balance(address, network, use_proxy)

            self.log(
                f"{Fore.CYAN+Style.BRIGHT}   Balance  :{Style.RESET_ALL}"
                f"{Fore.WHITE+Style.BRIGHT} {balance} {network['ticker']} {Style.RESET_ALL}"
            )

            if balance is None:
                self.log(
                    f"{Fore.CYAN+Style.BRIGHT}   Status   :{Style.RESET_ALL}"
                    f"{Fore.YELLOW+Style.BRIGHT} Fetch {network['ticker']} Token Balance Failed {Style.RESET_ALL}"
                )
                continue
            
            if balance < network['deploy']['amount']:
                self.log(
                    f"{Fore.CYAN+Style.BRIGHT}   Status   :{Style.RESET_ALL}"
                    f"{Fore.YELLOW+Style.BRIGHT} Insufficient {network['ticker']} Token Balance {Style.RESET_ALL}"
                )
                return
            
            tx_hash = await self.process_perform_deploy(account, address, network, use_proxy)
            if not tx_hash: continue

            submit = await self.deploy_transactions(address, network, tx_hash, use_proxy)
            if submit:
                self.log(
                    f"{Fore.CYAN+Style.BRIGHT}   Submit   :{Style.RESET_ALL}"
                    f"{Fore.GREEN+Style.BRIGHT} Success {Style.RESET_ALL}"
                )

            await self.print_timer()

    async def process_accounts(self, account: str, address: str, enabled_networks: list, option: int, use_proxy: bool, rotate_proxy: bool):
        is_valid = await self.process_check_connection(address, use_proxy, rotate_proxy)
        if is_valid:

            if option == 1:
                self.log(
                    f"{Fore.CYAN + Style.BRIGHT}Option  :{Style.RESET_ALL}"
                    f"{Fore.BLUE + Style.BRIGHT} Onchain GM {Style.RESET_ALL}"
                )
                for network in enabled_networks:
                    await self.process_option_1(account, address, network, use_proxy)

            elif option == 2:
                self.log(
                    f"{Fore.CYAN + Style.BRIGHT}Option  :{Style.RESET_ALL}"
                    f"{Fore.BLUE + Style.BRIGHT} Deploy Contract {Style.RESET_ALL}"
                )
                for network in enabled_networks:
                    await self.process_option_2(account, address, network, use_proxy)

            else:
                self.log(
                    f"{Fore.CYAN + Style.BRIGHT}Option  :{Style.RESET_ALL}"
                    f"{Fore.BLUE + Style.BRIGHT} Run All Features {Style.RESET_ALL}"
                )
                for network in enabled_networks:
                    await self.process_option_1(account, address, network, use_proxy)
                for network in enabled_networks:
                    await self.process_option_2(account, address, network, use_proxy)
            
    async def main(self):
        try:
            with open('accounts.txt', 'r') as file:
                accounts = [line.strip() for line in file if line.strip()]

            enabled_networks = []
            if IS_GIWA:
                enabled_networks.append(self.GIWA_NETWORK)
            if IS_GOKITE:
                enabled_networks.append(self.GOKITE_NETWORK)
            if IS_INTUITION:
                enabled_networks.append(self.INTUITION_NETWORK)
            if IS_PHAROS:
                enabled_networks.append(self.PHAROS_NETWORK)
            if IS_RISE:
                enabled_networks.append(self.RISE_NETWORK)
            if IS_XOS:
                enabled_networks.append(self.XOS_NETWORK)

            option, proxy_choice, rotate_proxy = self.print_question()

            use_proxy = True if proxy_choice == 1 else False

            while True:
                self.clear_terminal()
                self.welcome()
                self.log(
                    f"{Fore.GREEN + Style.BRIGHT}Account's Total: {Style.RESET_ALL}"
                    f"{Fore.WHITE + Style.BRIGHT}{len(accounts)}{Style.RESET_ALL}"
                )

                if use_proxy:
                    await self.load_proxies()
                
                separator = "=" * 25
                for account in accounts:
                    if account:
                        address = self.generate_address(account)

                        self.log(
                            f"{Fore.CYAN + Style.BRIGHT}{separator}[{Style.RESET_ALL}"
                            f"{Fore.WHITE + Style.BRIGHT} {self.mask_account(address)} {Style.RESET_ALL}"
                            f"{Fore.CYAN + Style.BRIGHT}]{separator}{Style.RESET_ALL}"
                        )

                        if not address:
                            self.log(
                                f"{Fore.CYAN + Style.BRIGHT}Status  :{Style.RESET_ALL}"
                                f"{Fore.RED + Style.BRIGHT} Invalid Private Key or Library Version Not Supported {Style.RESET_ALL}"
                            )
                            continue

                        self.HEADERS[address] = {
                            "Accept": "*/*",
                            "Accept-Language": "id-ID,id;q=0.9,en-US;q=0.8,en;q=0.7",
                            "Apikey": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJpc3MiOiJzdXBhYmFzZSIsInJlZiI6Inpldnp5enVwY2F6cmFpZGZ1ZWduIiwicm9sZSI6ImFub24iLCJpYXQiOjE3NTQxMzEwNzEsImV4cCI6MjA2OTcwNzA3MX0.FOoTuTzLq8Wg62fKHiBzRM7cPG3NgR8yrxbsOAvrW6k",
                            "Authorization": "Bearer eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJpc3MiOiJzdXBhYmFzZSIsInJlZiI6Inpldnp5enVwY2F6cmFpZGZ1ZWduIiwicm9sZSI6ImFub24iLCJpYXQiOjE3NTQxMzEwNzEsImV4cCI6MjA2OTcwNzA3MX0.FOoTuTzLq8Wg62fKHiBzRM7cPG3NgR8yrxbsOAvrW6k",
                            "Origin": "https://onchaingm.com",
                            "Referer": "https://onchaingm.com/",
                            "Sec-Fetch-Dest": "empty",
                            "Sec-Fetch-Mode": "cors",
                            "Sec-Fetch-Site": "cross-site",
                            "User-Agent": FakeUserAgent().random,
                            "X-Client-Info": "supabase-js-web/2.53.0"
                        }

                        await self.process_accounts(account, address, enabled_networks, option, use_proxy, rotate_proxy)
                        await asyncio.sleep(3)

                self.log(f"{Fore.CYAN + Style.BRIGHT}={Style.RESET_ALL}"*72)
                seconds = 24 * 60 * 60
                while seconds > 0:
                    formatted_time = self.format_seconds(seconds)
                    print(
                        f"{Fore.CYAN+Style.BRIGHT}[ Wait for{Style.RESET_ALL}"
                        f"{Fore.WHITE+Style.BRIGHT} {formatted_time} {Style.RESET_ALL}"
                        f"{Fore.CYAN+Style.BRIGHT}... ]{Style.RESET_ALL}"
                        f"{Fore.WHITE+Style.BRIGHT} | {Style.RESET_ALL}"
                        f"{Fore.BLUE+Style.BRIGHT}All Accounts Have Been Processed.{Style.RESET_ALL}",
                        end="\r"
                    )
                    await asyncio.sleep(1)
                    seconds -= 1

        except FileNotFoundError:
            self.log(f"{Fore.RED}File 'accounts.txt' Not Found.{Style.RESET_ALL}")
            return
        except Exception as e:
            self.log(f"{Fore.RED+Style.BRIGHT}Error: {e}{Style.RESET_ALL}")
            raise e

if __name__ == "__main__":
    try:
        bot = GM()
        asyncio.run(bot.main())
    except KeyboardInterrupt:
        print(
            f"{Fore.CYAN + Style.BRIGHT}[ {datetime.now().astimezone(wib).strftime('%x %X %Z')} ]{Style.RESET_ALL}"
            f"{Fore.WHITE + Style.BRIGHT} | {Style.RESET_ALL}"
            f"{Fore.RED + Style.BRIGHT}[ EXIT ] Onchain GM - BOT{Style.RESET_ALL}                                       "                              
        )