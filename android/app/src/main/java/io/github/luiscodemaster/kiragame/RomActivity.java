package io.github.luiscodemaster.kiragame;

import android.app.Activity;
import android.content.Intent;
import android.graphics.Color;
import android.net.Uri;
import android.os.Bundle;
import android.view.Gravity;
import android.widget.Button;
import android.widget.LinearLayout;
import android.widget.TextView;

import java.io.File;
import java.io.FileOutputStream;
import java.io.InputStream;
import java.io.OutputStream;

/* Abertura do app. Antes do jogo ele precisa de duas coisas, que ficam guardadas dentro do app:
 *  1. a ROM (a sua, com o patch PT-BR);
 *  2. o código do jogo, libeggoftime_game.so, gerado da sua ROM. O APK montado no seu PC já o traz dentro; o APK
 *     público (GitHub) não tem nada do jogo, então pede o arquivo.
 * Com as duas, mostra Jogar e os botões para trocar a ROM ou o código (uma versão nova do patch muda os dois); os
 * saves e as configurações ficam. */
public class RomActivity extends Activity {
    private static final int PICK_ROM = 1, PICK_LIB = 2;
    private TextView status;
    private Button pick, swapRom, swapLib;
    private int waiting;

    static File gameLib(android.content.Context c) {
        return new File(new File(c.getFilesDir(), "game"), "libeggoftime_game.so");
    }

    private boolean hasLib() {
        return new File(getApplicationInfo().nativeLibraryDir, "libeggoftime_game.so").exists() || gameLib(this).length() > 0;
    }

    @Override
    protected void onCreate(Bundle saved) {
        super.onCreate(saved);
        LinearLayout box = new LinearLayout(this);
        box.setOrientation(LinearLayout.VERTICAL);
        box.setGravity(Gravity.CENTER);
        box.setBackgroundColor(Color.BLACK);
        box.setPadding(48, 48, 48, 48);
        TextView title = new TextView(this);
        title.setText("Kira Game Recomp");
        title.setTextColor(Color.WHITE);
        title.setTextSize(26);
        title.setGravity(Gravity.CENTER);
        status = new TextView(this);
        status.setTextColor(Color.LTGRAY);
        status.setTextSize(16);
        status.setGravity(Gravity.CENTER);
        status.setPadding(0, 32, 0, 32);
        pick = new Button(this);
        pick.setOnClickListener(v -> {
            if (waiting == 0) play();
            else choose(waiting);
        });
        swapRom = new Button(this);
        swapRom.setText("Trocar ROM");
        swapRom.setOnClickListener(v -> choose(PICK_ROM));
        swapLib = new Button(this);
        swapLib.setText("Trocar código do jogo");
        swapLib.setOnClickListener(v -> choose(PICK_LIB));
        box.addView(title);
        box.addView(status);
        box.addView(pick);
        box.addView(swapRom);
        box.addView(swapLib);
        setContentView(box);
        next();
    }

    private void choose(int what) {
        Intent i = new Intent(Intent.ACTION_OPEN_DOCUMENT);
        i.addCategory(Intent.CATEGORY_OPENABLE);
        i.setType("*/*");
        startActivityForResult(i, what);
    }

    private void play() {
        startActivity(new Intent(this, KiraActivity.class));
        finish();
    }

    /* O próximo passo: pedir a ROM, pedir o código do jogo ou mostrar Jogar. */
    private void next() {
        boolean ready = KiraActivity.romFile(this).length() > 0 && hasLib();
        swapRom.setVisibility(ready ? android.view.View.VISIBLE : android.view.View.GONE);
        swapLib.setVisibility(ready ? android.view.View.VISIBLE : android.view.View.GONE);
        if (KiraActivity.romFile(this).length() == 0) {
            waiting = PICK_ROM;
            status.setText("Escolha a ROM do Death Note: Kira Game (a sua cópia, com o patch PT-BR aplicado). "
                    + "Ela é copiada para dentro do app uma vez só.");
            pick.setText("Escolher ROM (.nds)");
        } else if (!hasLib()) {
            waiting = PICK_LIB;
            status.setText("Agora escolha o código do jogo: o arquivo libeggoftime_game.so gerado da sua ROM "
                    + "(o mesmo patch PT-BR). Ele também fica guardado no app.");
            pick.setText("Escolher libeggoftime_game.so");
        } else {
            waiting = 0;
            status.setText("Pronto. Se aplicou uma versão nova do patch, troque a ROM e o código do jogo "
                    + "(os dois juntos); os saves continuam.");
            pick.setText("Jogar");
        }
    }

    @Override
    protected void onActivityResult(int request, int result, Intent data) {
        super.onActivityResult(request, result, data);
        if (result != RESULT_OK || data == null || data.getData() == null) return;
        Uri uri = data.getData();
        status.setText("Copiando...");
        pick.setEnabled(false);
        swapRom.setEnabled(false);
        swapLib.setEnabled(false);
        new Thread(() -> {
            String erro = request == PICK_ROM ? copy(uri, KiraActivity.romFile(this), "rom")
                                              : copy(uri, gameLib(this), "lib");
            runOnUiThread(() -> {
                pick.setEnabled(true);
                swapRom.setEnabled(true);
                swapLib.setEnabled(true);
                if (erro == null) next();
                else status.setText(erro);
            });
        }).start();
    }

    private String copy(Uri uri, File dest, String kind) {
        dest.getParentFile().mkdirs();
        File tmp = new File(dest.getPath() + ".tmp");
        byte[] head = new byte[64];
        long total = 0;
        try (InputStream in = getContentResolver().openInputStream(uri); OutputStream out = new FileOutputStream(tmp)) {
            byte[] buf = new byte[1 << 16];
            int n;
            while ((n = in.read(buf)) > 0) {
                if (total < head.length) System.arraycopy(buf, 0, head, (int) total, (int) Math.min(n, head.length - total));
                out.write(buf, 0, n);
                total += n;
            }
        } catch (Exception e) {
            tmp.delete();
            return "Não deu para ler o arquivo: " + e.getMessage();
        }
        if (kind.equals("rom")) {
            String code = new String(head, 12, 4, java.nio.charset.StandardCharsets.US_ASCII);
            if (!code.startsWith("A6D")) {
                tmp.delete();
                return "Esse arquivo não é o Death Note: Kira Game (código " + code.trim() + "). Escolha a ROM do jogo.";
            }
        } else {
            // ELF de 64 bits para ARM64 (e_machine 183)
            boolean elf = total > 64 && head[0] == 0x7f && head[1] == 'E' && head[2] == 'L' && head[3] == 'F'
                    && head[4] == 2 && (head[18] & 0xff) == 183;
            if (!elf) {
                tmp.delete();
                return "Esse arquivo não é o libeggoftime_game.so para Android (ARM64). Use o gerado para Android, "
                        + "não o .dll do Windows nem o .so do PC.";
            }
        }
        dest.delete();
        return tmp.renameTo(dest) ? null : "Não deu para guardar o arquivo.";
    }
}
