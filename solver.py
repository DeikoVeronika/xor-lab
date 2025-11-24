from Pyro4 import expose
import math
import io

class Solver:
    def __init__(self, workers=None, input_file_name=None, output_file_name=None):
        self.input_file_name = input_file_name
        self.output_file_name = output_file_name
        self.workers = workers
    
    def solve(self):
        try:
            with io.open(self.input_file_name, 'r', encoding='utf-8') as f:
                data = f.read()
        except IOError as e:
            print("Error reading input file: {}".format(e))
            return
        
        key = "parcspython"
        num_workers = len(self.workers) if self.workers else 0
        
        if num_workers == 0:
            print("No Workers available!")
            return
        
        chunk_size = int(math.ceil(len(data) / float(num_workers)))
        
        mapped_results = []
        
        for i in range(num_workers):
            start_index = i * chunk_size
            end_index = min((i + 1) * chunk_size, len(data))
            
            if start_index >= len(data):
                break
            
            chunk = data[start_index:end_index]
            
            try:
                result = self.workers[i].mymap(chunk, key)
                mapped_results.append(result.value)
            except Exception as e:
                print("Worker {} error: {}".format(i, e))
                mapped_results.append("")
        
        try:
            final_result = self.myreduce(mapped_results)
        except Exception as e:
            print("Merge error (Reduce): {}".format(e))
            return
        
        try:
            with io.open(self.output_file_name, 'w', encoding='utf-8') as f:
                f.write(final_result)
        except IOError as e:
            print("Error writing output file: {}".format(e))
            return

        print("The encrypted result is written to: {}".format(self.output_file_name))

        return final_result

        
    @staticmethod
    @expose
    def mymap(chunk, key):
        encrypted_chars = []
        key_len = len(key)
        
        for i, char in enumerate(chunk):
            try:
                val = ord(char) ^ ord(key[i % key_len])
                encrypted_chars.append(chr(val))
            except Exception:
                encrypted_chars.append(char)
        
        return "".join(encrypted_chars)
    
    @staticmethod
    @expose
    def myreduce(mapped_results):
        return "".join(mapped_results)