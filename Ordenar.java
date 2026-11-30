import java.util.ArrayDeque;
import java.util.ArrayList;
import java.util.Arrays;

public class Ordenar {
    static float[] entrada(int n) {
        int m = (int)Math.sqrt(n);
        float[] a = new float[n];
        Arrays.fill(a, -0.25f);
        for (int i = 0; i < m; i++) a[n-m+i] = (i * 256 / m) * 0.25f;
        for (int i = n-m-1; i+1 < n; i += 2) {
            float t = a[i]; a[i] = a[i+1]; a[i+1] = t;
        }
        return a;
    }

    static float[] dispersa(int n) {
        float[] a = new float[n];
        for (int i = 0; i < n; i++) {
            int x = i + 2026;
            x ^= x >>> 16;
            x *= 0x7feb352d;
            x ^= x >>> 15;
            x *= 0x846ca68b;
            x ^= x >>> 16;
            a[i] = (Integer.remainderUnsigned(x,257) - 1) * 0.25f;
        }
        return a;
    }

    static void bubble(float[] a) {
        for (int fin = a.length; fin > 1; fin--) {
            boolean cambios = false;
            for (int i = 1; i < fin; i++) {
                if (a[i-1] > a[i]) {
                    float t = a[i]; a[i] = a[i-1]; a[i-1] = t;
                    cambios = true;
                }
            }
            if (!cambios) break;
        }
    }

    static int limite(float[] a, int i, int j, float x, boolean superior) {
        while (i < j) {
            int m = i + (j-i)/2;
            if (a[m] < x || (superior && a[m] == x)) i = m+1;
            else j = m;
        }
        return i;
    }

    static void mezclar(float[] a, int izq, int medio, int fin) {
        izq = limite(a, izq, medio, a[medio], true);
        fin = limite(a, medio, fin, a[medio-1], false);
        if (izq == medio || medio == fin) return;
        float[] tmp = Arrays.copyOfRange(a, izq, medio);
        int i = 0, j = medio, k = izq;
        while (i < tmp.length && j < fin) {
            if (tmp[i] <= a[j]) a[k++] = tmp[i++];
            else a[k++] = a[j++];
        }
        System.arraycopy(tmp, i, a, k, tmp.length-i);
    }

    static void merge(float[] a) {
        ArrayList<Integer> cortes = new ArrayList<>();
        cortes.add(0);
        for (int i = 1; i < a.length; i++) if (a[i] < a[i-1]) cortes.add(i);
        cortes.add(a.length);
        while (cortes.size() > 2) {
            ArrayList<Integer> nuevos = new ArrayList<>();
            nuevos.add(0);
            for (int j = 0; j < cortes.size()-1; j += 2) {
                int fin = cortes.get(Math.min(j+2, cortes.size()-1));
                if (j+2 < cortes.size()) mezclar(a, cortes.get(j), cortes.get(j+1), fin);
                nuevos.add(fin);
            }
            cortes = nuevos;
        }
    }

    static class Nodo {
        final float x;
        int cantidad;
        Nodo izq, der;
        Nodo(float x, int cantidad) { this.x = x; this.cantidad = cantidad; }
    }

    static Nodo insertar(Nodo raiz, float x, int cantidad) {
        if (raiz == null) return new Nodo(x,cantidad);
        Nodo nodo = raiz;
        while (x != nodo.x) {
            if (x < nodo.x) {
                if (nodo.izq == null) { nodo.izq = new Nodo(x,cantidad); return raiz; }
                nodo = nodo.izq;
            } else {
                if (nodo.der == null) { nodo.der = new Nodo(x,cantidad); return raiz; }
                nodo = nodo.der;
            }
        }
        nodo.cantidad += cantidad;
        return raiz;
    }

    static void tree(float[] a) {
        Nodo raiz = null;
        for (int i = 0; i < a.length;) {
            int fin = i+1;
            while (fin < a.length && a[fin] == a[i]) fin++;
            raiz = insertar(raiz,a[i],fin-i);
            i = fin;
        }
        ArrayDeque<Nodo> pila = new ArrayDeque<>();
        Nodo nodo = raiz;
        int i = 0;
        while (nodo != null || !pila.isEmpty()) {
            while (nodo != null) { pila.push(nodo); nodo = nodo.izq; }
            nodo = pila.pop();
            Arrays.fill(a,i,i+nodo.cantidad,nodo.x);
            i += nodo.cantidad;
            nodo = nodo.der;
        }
    }

    static void hundir(float[] a, int i, int fin) {
        float valor = a[i];
        while (i < fin/2) {
            int j = i*2+1;
            if (j+1 < fin && a[j] < a[j+1]) j++;
            if (valor >= a[j]) break;
            a[i] = a[j]; i = j;
        }
        a[i] = valor;
    }

    static void heap(float[] a) {
        if (a.length < 2) return;
        float minimo = a[0];
        for (float x : a) if (x < minimo) minimo = x;
        for (int i = a.length/2-1; i >= 0; i--) hundir(a,i,a.length);
        for (int fin = a.length-1; fin > 0 && a[0] != minimo; fin--) {
            float t = a[0]; a[0] = a[fin]; a[fin] = t;
            hundir(a,0,fin);
        }
    }

    static void counting(float[] a) {
        int[] cuentas = new int[257];
        for (float x : a) cuentas[(int)(4*x + 1)]++;
        int i = 0;
        for (int k = 0; k < cuentas.length; k++) {
            int fin = i + cuentas[k];
            Arrays.fill(a,i,fin,(k-1)*0.25f);
            i = fin;
        }
    }

    static boolean verificar(float[] a) {
        int n = a.length, m = (int)Math.sqrt(n);
        for (int i = 0; i < n-m; i++) if (a[i] != -0.25f) return false;
        for (int j = 0; j < m; j++)
            if (a[n-m+j] != (j * 256 / m) * 0.25f) return false;
        return true;
    }

    public static void main(String[] args) throws Exception {
        int n = Integer.parseInt(args[1]);
        boolean aleatoria = args.length > 2 && args[2].equals("dispersa");
        float[] a = aleatoria ? dispersa(n) : entrada(n);
        long inicio = System.nanoTime();
        switch (args[0]) {
            case "Bubble" -> bubble(a);
            case "Merge" -> merge(a);
            case "Tree" -> tree(a);
            case "Heap" -> heap(a);
            case "Counting" -> counting(a);
            default -> throw new IllegalArgumentException(args[0]);
        }
        System.out.println(System.nanoTime() - inicio);
        System.out.flush();
        System.in.read();
        boolean correcto;
        if (aleatoria) {
            float[] referencia = dispersa(n);
            Arrays.sort(referencia);
            correcto = Arrays.equals(a,referencia);
        } else correcto = verificar(a);
        System.out.println(correcto ? "OK" : "ERROR");
    }
}
