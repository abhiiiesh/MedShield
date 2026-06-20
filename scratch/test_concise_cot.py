import re

def generate_cot(prompt: str, answer: str, concise: bool = False) -> str:
    # 1. Numeral System Conversion
    if re.search(r"numeral system|roman numeral", prompt, re.IGNORECASE):
        target_match = re.search(r"write the number (\d+) in the", prompt, re.IGNORECASE)
        target_num = target_match.group(1) if target_match else "the number"
        if concise:
            return f"1. Decimal {target_num} converts to Roman numeral {answer}."
            
        examples = []
        for line in prompt.strip().split("\n"):
            if "->" in line and not "write the number" in line:
                examples.append(line.strip())
        cot = (
            "1. Let's analyze the given numeral system conversion examples:\n"
            + "\n".join(f"   - {ex}" for ex in examples) + "\n"
            + f"   These examples correspond to converting decimal numbers to standard Roman numerals.\n"
            + f"2. We need to convert the target decimal number {target_num} to the Wonderland numeral system.\n"
            + f"3. Let's write {target_num} in Roman numerals:\n"
            + f"   - The decimal {target_num} is represented as {answer} in Roman numerals.\n"
            + f"4. Therefore, the converted output is {answer}."
        )
        return cot

    # 2. Physics / Gravity
    elif re.search(r"gravitational constant|falling distance", prompt, re.IGNORECASE):
        obs = []
        g_vals = []
        for line in prompt.strip().split("\n"):
            match = re.search(r"For t\s*=\s*([\d\.]+)s,\s*distance\s*=\s*([\d\.]+)\s*m", line, re.IGNORECASE)
            if match:
                t = float(match.group(1))
                d = float(match.group(2))
                g_est = 2.0 * d / (t ** 2)
                g_vals.append(g_est)
                obs.append(f"For t = {t}s, distance = {d} m => g ~ 2 * {d} / {t}^2 ~ {g_est:.2f} m/s^2")
        
        target_match = re.search(r"falling distance for t\s*=\s*([\d\.]+)s", prompt, re.IGNORECASE)
        t_target = float(target_match.group(1)) if target_match else 1.0
        
        g_avg = sum(g_vals) / len(g_vals) if g_vals else 9.8
        if concise:
            return f"1. Using d = 0.5 * g * t^2, the observations yield an average g ~ {g_avg:.2f} m/s^2.\n2. For t = {t_target}s, d = 0.5 * {g_avg:.2f} * {t_target}^2 ~ {answer} m."
            
        cot = (
            "1. We are given the formula for falling distance: d = 0.5 * g * t^2.\n"
            + "2. Let's estimate the secret gravitational constant g from the observations:\n"
            + "\n".join(f"   - {ob}" for ob in obs) + "\n"
            + f"   The average estimated gravitational constant g is approximately {g_avg:.3f} m/s^2.\n"
            + f"3. Now we compute the falling distance for the target time t = {t_target}s using the calculated g:\n"
            + f"   d = 0.5 * g * t^2 = 0.5 * {g_avg:.3f} * ({t_target}^2) ~ {answer} m.\n"
            + f"4. Therefore, the falling distance is {answer}."
        )
        return cot

    # 3. Unit Conversion
    elif re.search(r"unit conversion|convert the following measurement", prompt, re.IGNORECASE):
        examples = []
        ratios = []
        for line in prompt.strip().split("\n"):
            match = re.search(r"([\d\.]+)\s*m\s+becomes\s+([\d\.]+)", line, re.IGNORECASE)
            if match:
                orig = float(match.group(1))
                conv = float(match.group(2))
                ratio = conv / orig
                ratios.append(ratio)
                examples.append(f"{orig} m becomes {conv} => ratio = {conv} / {orig} ~ {ratio:.4f}")
        
        target_match = re.search(r"measurement:\s*([\d\.]+)\s*m", prompt, re.IGNORECASE)
        x_target = float(target_match.group(1)) if target_match else 1.0
        
        k_avg = sum(ratios) / len(ratios) if ratios else 1.0
        if concise:
            return f"1. The examples show a secret conversion ratio k ~ {k_avg:.4f}.\n2. Target: {x_target} * {k_avg:.4f} ~ {answer}."
            
        cot = (
            "1. We are given examples of a secret unit conversion:\n"
            + "\n".join(f"   - {ex}" for ex in examples) + "\n"
            + f"   Checking the examples, the conversion multiplier k = converted / original is approximately {k_avg:.4f}.\n"
            + f"2. We apply this conversion multiplier to the target measurement {x_target} m:\n"
            + f"   {x_target} * {k_avg:.4f} ~ {answer}.\n"
            + f"3. Therefore, the converted value is {answer}."
        )
        return cot

    # 4. Text Decryption / Cipher
    elif re.search(r"encryption rules are used on text|decrypt the following text", prompt, re.IGNORECASE):
        mapping = {}
        examples = []
        for line in prompt.strip().split("\n"):
            if "->" in line:
                parts = line.split("->")
                cipher_phrase = parts[0].strip()
                plain_phrase = parts[1].strip()
                c_words = cipher_phrase.split()
                p_words = plain_phrase.split()
                if len(c_words) == len(p_words):
                    for cw, pw in zip(c_words, p_words):
                        if len(cw) == len(pw):
                            for cc, pc in zip(cw, pw):
                                mapping[cc] = pc
                examples.append(f"{cipher_phrase} -> {plain_phrase}")
                
        target_match = re.search(r"decrypt the following text:\s*(.*)", prompt, re.IGNORECASE)
        txt_target = target_match.group(1).strip() if target_match else "text"
        
        if concise:
            return f"1. Aligning examples builds character mapping: cipher -> plain.\n2. Translating '{txt_target}' word-by-word yields '{answer}'."
            
        # Build step-by-step decryption details for the target words
        decryption_steps = []
        for word in txt_target.split():
            mapped_chars = []
            for c in word:
                p = mapping.get(c, c)
                mapped_chars.append(f"'{c}'->'{p}'")
            decryption_steps.append(f"   - '{word}' using mapping: " + ", ".join(mapped_chars) + f" => '{''.join(mapping.get(char, char) for char in word)}'")
            
        cot = (
            "1. We analyze the example text encryptions to discover the substitution rules:\n"
            + "\n".join(f"   - {ex}" for ex in examples) + "\n"
            + "2. By mapping letters from ciphertext to plaintext across words, we construct the character substitution dictionary:\n"
            + "\n".join(decryption_steps) + "\n"
            + f"3. Translating the words in '{txt_target}' yields '{answer}'.\n"
            + f"4. Therefore, the decrypted text is '{answer}'."
        )
        return cot

    # 5. Bit Manipulation
    elif re.search(r"bit manipulation", prompt, re.IGNORECASE):
        target_match = re.search(r"output for:\s*([01]+)", prompt, re.IGNORECASE)
        bin_target = target_match.group(1) if target_match else "binary"
        if concise:
            return f"1. Applying the 8-bit logical transformation rule to {bin_target} yields {answer}."
            
        examples = []
        for line in prompt.strip().split("\n"):
            if "->" in line and not "output for" in line:
                examples.append(line.strip())
        cot = (
            "1. We are given example transformations of 8-bit binary numbers:\n"
            + "\n".join(f"   - {ex}" for ex in examples) + "\n"
            + "   The secret rule involves operations like bit shifts, rotations, XOR, AND, OR, NOT, etc.\n"
            + f"2. Applying the determined logical transformation to the target input {bin_target} yields {answer}.\n"
            + f"3. Therefore, the output is {answer}."
        )
        return cot

    # 6. Equation Rules (Default / Fallback)
    else:
        target_match = re.search(r"result for:\s*(.*)", prompt, re.IGNORECASE)
        eq_target = target_match.group(1).strip() if target_match else "equation"
        if concise:
            return f"1. Applying the symbolic equation transformation pattern to '{eq_target}' yields {answer}."
            
        examples = []
        for line in prompt.strip().split("\n"):
            if "->" in line and not "result for" in line:
                examples.append(line.strip())
        cot = (
            "1. We are given examples of symbolic transformation rules applied to equations:\n"
            + "\n".join(f"   - {ex}" for ex in examples) + "\n"
            + f"2. Following the pattern of symbol placement and mapping observed in the examples, we transform the target expression '{eq_target}'.\n"
            + f"3. The result of this transformation is {answer}.\n"
            + f"4. Therefore, the answer is {answer}."
        )
        return cot

# Test sample outputs
sample_unit_prompt = """In Alice's Wonderland, a secret unit conversion is applied to measurements. For example:
10.08 m becomes 6.69
17.83 m becomes 11.83
Now, convert the following measurement: 25.09 m"""
print("=== CONCISE UNIT COT ===")
print(generate_cot(sample_unit_prompt, "16.65", concise=True))

sample_gravity_prompt = """In Alice's Wonderland, the gravitational constant has been secretly changed. Here are some example observations:
For t = 1.37s, distance = 14.92 m
For t = 4.27s, distance = 144.96 m
Now, determine the falling distance for t = 4.41s given d = 0.5*g*t^2."""
print("\n=== CONCISE GRAVITY COT ===")
print(generate_cot(sample_gravity_prompt, "154.62", concise=True))

sample_decrypt_prompt = """In Alice's Wonderland, secret encryption rules are used on text. Here are some examples:
ucoov pwgtfyoqg -> queen discovers
Now, decrypt the following text: trb wzrswvog"""
print("\n=== CONCISE DECRYPTION COT ===")
print(generate_cot(sample_decrypt_prompt, "cat imagines", concise=True))
