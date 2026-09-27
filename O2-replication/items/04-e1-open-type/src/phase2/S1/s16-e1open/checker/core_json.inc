// ------------------------------------------------------------------ minimal JSON
struct J {
    enum T { NUL, NUM, STR, ARR, OBJ, BOOL } t = NUL;
    double num = 0;
    std::string str;
    std::vector<J> arr;
    std::vector<std::pair<std::string, J>> obj;
    const J& at(const std::string& k) const {
        for (auto& kv : obj)
            if (kv.first == k) return kv.second;
        throw std::runtime_error("json key " + k);
    }
};
struct JP {
    const std::string& s;
    size_t p = 0;
    JP(const std::string& s_) : s(s_) {}
    void ws() {
        while (p < s.size() && isspace((unsigned char)s[p])) p++;
    }
    J parse() {
        ws();
        J v;
        if (p >= s.size()) throw std::runtime_error("json eof");
        char c = s[p];
        if (c == '[') {
            v.t = J::ARR;
            p++;
            ws();
            if (s[p] == ']') {
                p++;
                return v;
            }
            while (true) {
                v.arr.push_back(parse());
                ws();
                if (s[p] == ',') {
                    p++;
                    continue;
                }
                if (s[p] == ']') {
                    p++;
                    break;
                }
                throw std::runtime_error("json array");
            }
        } else if (c == '{') {
            v.t = J::OBJ;
            p++;
            ws();
            if (s[p] == '}') {
                p++;
                return v;
            }
            while (true) {
                ws();
                J k = parse();
                if (k.t != J::STR) throw std::runtime_error("json key");
                ws();
                if (s[p] != ':') throw std::runtime_error("json colon");
                p++;
                J val = parse();
                v.obj.push_back({k.str, val});
                ws();
                if (s[p] == ',') {
                    p++;
                    continue;
                }
                if (s[p] == '}') {
                    p++;
                    break;
                }
                throw std::runtime_error("json object");
            }
        } else if (c == '"') {
            v.t = J::STR;
            p++;
            while (s[p] != '"') {
                if (s[p] == '\\') {
                    p++;
                    v.str += s[p++];
                } else
                    v.str += s[p++];
            }
            p++;
        } else if (c == 't' || c == 'f') {
            v.t = J::BOOL;
            v.num = (c == 't');
            p += (c == 't') ? 4 : 5;
        } else if (c == 'n') {
            v.t = J::NUL;
            p += 4;
        } else {
            v.t = J::NUM;
            size_t q = p;
            while (q < s.size() && (isdigit((unsigned char)s[q]) || s[q] == '-' || s[q] == '+' || s[q] == '.' ||
                                    s[q] == 'e' || s[q] == 'E'))
                q++;
            v.num = atof(s.substr(p, q - p).c_str());
            v.str = s.substr(p, q - p);
            p = q;
        }
        return v;
    }
};

