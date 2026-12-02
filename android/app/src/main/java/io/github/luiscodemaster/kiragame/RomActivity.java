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

/* Abertura do app: na primeira vez pede a ROM (a sua, já com o patch PT-BR) e copia para o armazenamento interno;
 * depois vai direto ao jogo. Para trocar a ROM: segure o ícone > Informações do app > Limpar armazenamento,
. */
public class RomActivity extends Activity {
    private static final int PICK = 1;
    private TextView status;

    @Override
    protected void onCreate(Bundle saved) {
        super.onCreate(saved);
        boolean trocar = getIntent().getBooleanExtra("trocar", false);
        if (KiraActivity.romFile(this).length() > 0 && !trocar) {
            startGame();
            return;
        }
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
        status.setText("Escolha a ROM do Death Note: Kira Game (a sua cópia, com o patch PT-BR aplicado). "
                + "Ela é copiada para dentro do app uma vez só.");
        status.setTextColor(Color.LTGRAY);
        status.setTextSize(16);
        status.setGravity(Gravity.CENTER);
        status.setPadding(0, 32, 0, 32);
        Button pick = new Button(this);
        pick.setText("Escolher ROM (.nds)");
        pick.setOnClickListener(v -> {
            Intent i = new Intent(Intent.ACTION_OPEN_DOCUMENT);
            i.addCategory(Intent.CATEGORY_OPENABLE);
            i.setType("*/*");
            startActivityForResult(i, PICK);
        });
        box.addView(title);
        box.addView(status);
        box.addView(pick);
        setContentView(box);
    }

    @Override
    protected void onActivityResult(int request, int result, Intent data) {
        super.onActivityResult(request, result, data);
        if (request != PICK || result != RESULT_OK || data == null || data.getData() == null) return;
        Uri uri = data.getData();
        status.setText("Copiando a ROM...");
        new Thread(() -> {
            String erro = copy(uri);
            runOnUiThread(() -> {
                if (erro == null) startGame();
                else status.setText(erro);
            });
        }).start();
    }

    private String copy(Uri uri) {
        File dest = KiraActivity.romFile(this), tmp = new File(getFilesDir(), "rom.tmp");
        try (InputStream in = getContentResolver().openInputStream(uri); OutputStream out = new FileOutputStream(tmp)) {
            byte[] buf = new byte[1 << 16];
            byte[] head = new byte[16];
            long total = 0;
            int n;
            while ((n = in.read(buf)) > 0) {
                if (total < 16) System.arraycopy(buf, 0, head, (int) total, (int) Math.min(n, 16 - total));
                out.write(buf, 0, n);
                total += n;
            }
            String code = new String(head, 12, 4, "US-ASCII");
            if (!code.startsWith("A6D")) {
                tmp.delete();
                return "Esse arquivo não é o Death Note: Kira Game (código " + code.trim() + "). Escolha a ROM do jogo.";
            }
        } catch (Exception e) {
            tmp.delete();
            return "Não deu para ler o arquivo: " + e.getMessage();
        }
        dest.delete();
        return tmp.renameTo(dest) ? null : "Não deu para guardar a ROM.";
    }

    private void startGame() {
        startActivity(new Intent(this, KiraActivity.class));
        finish();
    }
}
