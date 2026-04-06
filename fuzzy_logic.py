import numpy as np

# CLASS LOGIKA FUZZY

class FuzzyPredictor:
    def __init__(self, config):
        self.config = config

    def _trapmf(self, x, params):
        a, b, c, d = params
        val1 = (x - a) / (b - a) if b > a else (1.0 if x >= b else 0.0)
        val2 = (d - x) / (d - c) if d > c else (1.0 if x <= c else 0.0)
        return max(0, min(val1, 1, val2))

    def _calculate_tsukamoto_z(self, alpha, consequent_label):
        """
        Menghitung nilai z (output tegas) untuk satu aturan Tsukamoto.
        Mengasumsikan fungsi keanggotaan output bersifat monoton.
        """
        # Logika inversi monoton berdasarkan script MATLAB
        if consequent_label == 'Sedikit':  # Dianggap monoton menurun
            # z(r) = 720 - alpha(r) * (720 - 500);
            start_range, end_range = 500, 720
            return end_range - alpha * (end_range - start_range)

        elif consequent_label == 'Sedang':  # Dianggap monoton naik
            # z(r) = 680 + alpha(r) * (900 - 680);
            start_range, end_range = 680, 900
            return start_range + alpha * (end_range - start_range)

        elif consequent_label == 'Banyak':  # Dianggap monoton naik
            # z(r) = 870 + alpha(r) * (1100 - 870);
            start_range, end_range = 870, 1100
            return start_range + alpha * (end_range - start_range)

        # Fallback
        return 0

    def predict(self, inputs):
        # 1.Fuzzifikasi
        mu_vals = {key: [self._trapmf(inputs[key], p) for p in self.config['inputs'][key]['mfs'].values()]
                   for key in self.config['inputs'].keys()}

        # 2.Evaluasi Aturan (Inferensi)
        active_rules = []
        for i, rule in enumerate(self.config['rules']):
            alpha = min(mu_vals['riwayatPenjualan'][rule[0]-1],
                        mu_vals['stokSisa'][rule[1]-1],
                        mu_vals['jumlahPelanggan'][rule[2]-1],
                        mu_vals['jenisHari'][rule[3]-1],
                        mu_vals['hariKhusus'][rule[4]-1])  # Input ke-5

            if alpha > 0:
                active_rules.append(
                    {'alpha': alpha, 'consequent_idx': rule[5], 'rule_index': i})

        if not active_rules:
            return {
                "inputs": inputs, "mu_vals": mu_vals, "active_rules": [],
                "mamdani_result": 0, "tsukamoto_result": 0,
                "mamdani_agg_data": {}, "mamdani_num": 0, "mamdani_den": 0,
                "tsukamoto_z_details": []
            }

        # 3. Defuzzifikasi
        # Tsukamoto
        tsukamoto_z_vals = []
        for rule in active_rules:
            out_label = self.config['rule_labels']['out'][rule['consequent_idx'] - 1]
            z = self._calculate_tsukamoto_z(rule['alpha'], out_label)
            tsukamoto_z_vals.append({'z': z, 'rule': rule})

        tsukamoto_num = sum(item['rule']['alpha'] * item['z']
                            for item in tsukamoto_z_vals)
        tsukamoto_den = sum(rule['alpha'] for rule in active_rules)
        tsukamoto_result = tsukamoto_num / \
            tsukamoto_den if tsukamoto_den > 0 else 0

        # Mamdani 
        output_def = self.config['output']['jumlahProduksi']
        x_range = np.arange(output_def['range']
                            [0], output_def['range'][1] + 1, 1)
        implication_results = {}
        for out_label in self.config['rule_labels']['out']:
            implication_results[out_label] = np.zeros_like(
                x_range, dtype=float)

        aggregated_mu = np.zeros_like(x_range, dtype=float)

        for rule in active_rules:
            out_label = self.config['rule_labels']['out'][rule['consequent_idx'] - 1]
            params = output_def['mfs'][out_label]
            clipped_mu = np.minimum(
                rule['alpha'], [self._trapmf(x, params) for x in x_range])
            implication_results[out_label] = np.maximum(
                implication_results[out_label], clipped_mu)

        for clipped_mu in implication_results.values():
            aggregated_mu = np.maximum(aggregated_mu, clipped_mu)

        mamdani_den = np.sum(aggregated_mu)
        mamdani_num = np.sum(x_range * aggregated_mu)
        mamdani_result = mamdani_num / mamdani_den if mamdani_den > 0 else 0

        return {
            "inputs": inputs, "mu_vals": mu_vals, "active_rules": active_rules,
            "mamdani_result": mamdani_result,
            "tsukamoto_result": tsukamoto_result,
            "mamdani_agg_data": {'x': x_range, 'y': aggregated_mu, 'implications': implication_results},
            "mamdani_num": mamdani_num, "mamdani_den": mamdani_den,
            "tsukamoto_z_details": tsukamoto_z_vals
        }
