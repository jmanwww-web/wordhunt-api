from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse

app = FastAPI()
app.mount("/static", StaticFiles(directory="static"), name="static")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)
#allows app to talk to frontend when relevant

@app.get("/")
def root():
    return FileResponse("static/index.html")

class TrieNode:
    __slots__ = ('children', 'is_word')
    def __init__(self):
        self.children = {}
        self.is_word = False

class Trie:
    def __init__(self):
        self.root = TrieNode()

    def insert(self, word):
        node = self.root
        for ch in word:
            if ch not in node.children:
                node.children[ch] = TrieNode()
            node = node.children[ch]
        node.is_word = True

    def starts_with(self, prefix) -> bool:
        node = self.root
        for ch in prefix:
            if ch not in node.children:
                return False
            node = node.children[ch]
        return True

    def search(self, word) -> bool:
        node = self.root
        for ch in word:
            if ch not in node.children:
                return False
            node = node.children[ch]
        return node.is_word


trie = Trie()
with open("sowpods.txt") as f:
    for word in f:
        trie.insert(word.strip().lower())
        
        
        
def dfs(r, c, current_word, visited, grid_list, valid_words_list):
    current_word += grid_list[r][c]
    visited.add((r, c))
    
    if not trie.starts_with(current_word): 
        visited.remove((r, c))
        return 
    
    if len(current_word) >= 5 and trie.search(current_word): 
        if current_word not in valid_words_list:
            valid_words_list.append(current_word) 
    
    for dr in [-1, 0, 1]: 
        for dc in [-1, 0, 1]: 
            if dr == 0 and dc == 0: 
                continue 
            nr, nc = r + dr, c + dc 
            if 0 <= nr < 4 and 0 <= nc < 4 and (nr, nc) not in visited: 
                dfs(nr, nc, current_word, visited, grid_list, valid_words_list) 

    visited.remove((r, c))

def best_words(ltrs):
    '''
    Purpose: Identify the best possible words available on the word wall board
    Parameters:
        ltrs: String containing the letters in order they appear on the board as conventionally read (str)
    Return: List of the highest value/length letters available on the board (list)
    Restrictions:
        grid size: this function being prepared only for a 4x4 grid of letters
    '''
    ltrs = ltrs.lower()
    grid_list = [[ltrs[0], ltrs[1], ltrs[2], ltrs[3]],
                 [ltrs[4], ltrs[5], ltrs[6], ltrs[7]],
                 [ltrs[8], ltrs[9], ltrs[10], ltrs[11]],
                 [ltrs[12], ltrs[13], ltrs[14], ltrs[15]]]
    valid_words_list = []
    current_word = ''
    
    for r, row in enumerate(grid_list):
        for c, letter in enumerate(row):
            dfs(r, c, '', set(), grid_list, valid_words_list)
    
    valid_words_list.sort(key=len, reverse=True)
    
    return valid_words_list

@app.get("/solve")
def solve(letters: str):
    if len(letters) != 16:
        return {"error": "Must provide exactly 16 letters"}
    results = best_words(letters)
    return {"words": results[:50]}

